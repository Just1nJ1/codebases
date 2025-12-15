import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)

def calculate_angle(p1, p2, p3):
    v1 = np.array(p1) - np.array(p2)
    v2 = np.array(p3) - np.array(p2)
    cosine = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-8)
    return np.degrees(np.arccos(np.clip(cosine, -1.0, 1.0)))

def is_finger_curled(landmarks, mcp_idx, pip_idx, dip_idx, tip_idx):
    p1 = [landmarks[mcp_idx].x, landmarks[mcp_idx].y]
    p2 = [landmarks[pip_idx].x, landmarks[pip_idx].y]
    p3 = [landmarks[dip_idx].x, landmarks[dip_idx].y]
    p4 = [landmarks[tip_idx].x, landmarks[tip_idx].y]
    angle_pip = calculate_angle(p1, p2, p3)
    angle_dip = calculate_angle(p2, p3, p4)
    return angle_pip < 130 or angle_dip < 130  # relaxed for partial curls

def is_index_extended_up(landmarks):
    p1 = [landmarks[5].x, landmarks[5].y]  # mcp
    p2 = [landmarks[6].x, landmarks[6].y]  # pip
    p3 = [landmarks[7].x, landmarks[7].y]  # dip
    p4 = [landmarks[8].x, landmarks[8].y]  # tip
    angle_pip = calculate_angle(p1, p2, p3)
    angle_dip = calculate_angle(p2, p3, p4)
    straight = angle_pip > 150 and angle_dip > 150  # relaxed for reliability
    up = landmarks[8].y < landmarks[5].y  # pointing up
    return straight and up

def is_thumb_extended(landmarks, hand_label):
    p1 = [landmarks[2].x, landmarks[2].y]  # mcp
    p2 = [landmarks[3].x, landmarks[3].y]  # ip
    p3 = [landmarks[4].x, landmarks[4].y]  # tip
    angle = calculate_angle(p1, p2, p3)
    straight = angle > 150  # relaxed for reliability
    thumb_x = landmarks[4].x
    index_x = landmarks[5].x
    sep = abs(thumb_x - index_x) > 0.02  # relaxed for smaller hands/distances
    if hand_label == 'Right':
        side = thumb_x < index_x
    else:
        side = thumb_x > index_x
    return straight and sep and side

def is_pen_gesture(landmarks, hand_label):
    thumb_ext = is_thumb_extended(landmarks, hand_label)
    index_ext = is_index_extended_up(landmarks)
    middle_c = is_finger_curled(landmarks, 9, 10, 11, 12)
    ring_c = is_finger_curled(landmarks, 13, 14, 15, 16)
    pinky_c = is_finger_curled(landmarks, 17, 18, 19, 20)
    return thumb_ext and index_ext and middle_c and ring_c and pinky_c

def normalize_stroke(points):
    points = np.array(points, dtype=float)
    if len(points) < 2:
        return points
    c = np.mean(points, axis=0)
    points -= c
    max_dist = np.max(np.sqrt(np.sum(points**2, axis=1)))
    if max_dist > 0:
        points /= max_dist
    return points

def resample_stroke(points, n=64):
    points = np.array(points, dtype=float)
    if len(points) <= 1:
        return np.tile(points[0] if len(points) > 0 else np.array([0.0, 0.0]), (n, 1))
    diffs = np.diff(points, axis=0)
    lengths = np.sqrt(np.sum(diffs**2, axis=1))
    
    # Find huge jumps (normalized coords)
    JUMP_THRESHOLD = 0.3  # Tunable: 30% of unit radius?
    is_jump = lengths > JUMP_THRESHOLD
    
    lengths_mod = lengths.copy()
    lengths_mod[is_jump] = 0  # Treat jumps as instant transition
    
    cum_lengths = np.cumsum(lengths_mod)
    cum_lengths = np.insert(cum_lengths, 0, 0.0)
    total_length = cum_lengths[-1]
    
    if total_length == 0:
         return np.tile(np.mean(points, axis=0), (n, 1))
         
    t = np.linspace(0, total_length, n)
    resampled = np.zeros((n, 2))
    
    for i in range(n):
        j = np.searchsorted(cum_lengths, t[i], side='right') - 1
        if j >= len(points) - 1:
            resampled[i] = points[-1]
        else:
            if lengths_mod[j] == 0: 
                resampled[i] = points[j+1] # Snap to end of jump
            else:
                 frac = (t[i] - cum_lengths[j]) / lengths_mod[j]
                 resampled[i] = points[j] * (1 - frac) + points[j + 1] * frac
    return resampled

def dtw_distance(s1, s2):
    n, m = len(s1), len(s2)
    dtw_matrix = np.full((n + 1, m + 1), np.inf)
    dtw_matrix[0, 0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = np.linalg.norm(s1[i - 1] - s2[j - 1]) ** 2
            dtw_matrix[i, j] = cost + min(
                dtw_matrix[i - 1, j],
                dtw_matrix[i, j - 1],
                dtw_matrix[i - 1, j - 1]
            )
    return np.sqrt(dtw_matrix[n, m])

# Define templates
templates_raw = {}
n_points = 32

# 0: circle
theta = np.linspace(0, 2 * np.pi, n_points)
templates_raw[0] = np.column_stack((0.5 + 0.3 * np.cos(theta), 0.5 + 0.3 * np.sin(theta)))

# 1: vertical line
y = np.linspace(0.1, 0.9, n_points)
templates_raw[1] = np.column_stack((np.full(n_points, 0.5), y))

# 2: Z shape (Corrected to be more 2-like: curve top, diagonal down, straight base)
theta = np.linspace(0, np.pi, n_points // 2)[::-1] # Top curve (half circle)
x1 = 0.5 + 0.3 * np.cos(theta)
y1 = 0.3 + 0.2 * np.sin(theta)
x2 = np.linspace(x1[-1], 0.2, n_points // 4) # Diagonal down-left
y2 = np.linspace(y1[-1], 0.9, n_points // 4)
x3 = np.linspace(0.2, 0.8, n_points // 4) # Base horizontal
y3 = np.full(n_points // 4, 0.9)
x = np.concatenate((x1, x2, x3))
y = np.concatenate((y1, y2, y3))
templates_raw[2] = np.column_stack((x[:n_points], y[:n_points]))

# 3: two half circles
theta1 = np.linspace(np.pi, 0, n_points // 2)
x1 = 0.5 + 0.3 * np.cos(theta1)
y1 = 0.2 + 0.2 * np.sin(theta1)
theta2 = np.linspace(np.pi, 0, n_points // 2)
x2 = 0.5 + 0.3 * np.cos(theta2)
y2 = 0.6 + 0.2 * np.sin(theta2)
x = np.concatenate((x1[:-1], x2))
y = np.concatenate((y1[:-1], y2))
templates_raw[3] = np.column_stack((x[:n_points], y[:n_points]))

# 4: left vertical, horiz, right vertical
np3 = n_points // 3
y1 = np.linspace(0.1, 0.9, np3)
x1 = np.full(np3, 0.2)
x2 = np.linspace(0.2, 0.8, np3)
y2 = np.full(np3, 0.5)
y3 = np.linspace(0.5, 0.9, n_points - 2 * np3)
x3 = np.full(len(y3), 0.8)
x = np.concatenate((x1, x2[1:], x3[1:]))
y = np.concatenate((y1, y2[1:], y3[1:]))
templates_raw[4] = np.column_stack((x[:n_points], y[:n_points]))

# 5: S shape approx
theta = np.linspace(0, np.pi, n_points)
x = 0.5 + 0.3 * np.sin(theta)
y = 0.5 + 0.4 * np.cos(theta)
templates_raw[5] = np.column_stack((x, y))

# 6: Spiraling loop (Down, then loop bottom) - Standard handwriting
theta = np.linspace(np.pi / 2, 2.5 * np.pi, n_points) 
x = 0.5 + 0.3 * np.cos(theta) * (1 - 0.5 * np.linspace(0, 1, n_points)) # Spiral inward? 
# Simpler: Stroke down, then circle at bottom.
n_line = n_points // 3
x1 = np.linspace(0.7, 0.3, n_line) # Diagonal down
y1 = np.linspace(0.1, 0.7, n_line)
theta = np.linspace(np.pi, -np.pi, n_points - n_line) # Circle
x2 = 0.45 + 0.25 * np.cos(theta)
y2 = 0.7 + 0.25 * np.sin(theta)
x = np.concatenate((x1, x2))
y = np.concatenate((y1, y2))
templates_raw[6] = np.column_stack((x[:n_points], y[:n_points]))

# 7: horiz then diagonal
np2 = n_points // 2
x1 = np.linspace(0.1, 0.9, np2)
y1 = np.full(np2, 0.1)
x2 = np.linspace(0.9, 0.5, np2)
y2 = np.linspace(0.1, 0.9, np2)
x = np.concatenate((x1[:-1], x2))
y = np.concatenate((y1[:-1], y2))
templates_raw[7] = np.column_stack((x[:n_points], y[:n_points]))

# 8: figure 8
np2 = n_points // 2
theta1 = np.linspace(0, 2 * np.pi, np2)
x1 = 0.5 + 0.15 * np.cos(theta1)
y1 = 0.3 + 0.15 * np.sin(theta1)
theta2 = np.linspace(0, 2 * np.pi, np2)
x2 = 0.5 + 0.15 * np.cos(theta2)
y2 = 0.7 + 0.15 * np.sin(theta2)
x = np.concatenate((x1[:-1], x2))
y = np.concatenate((y1[:-1], y2))
templates_raw[8] = np.column_stack((x[:n_points], y[:n_points]))

# 9: circle with tail up
theta = np.linspace(2 * np.pi, 0, n_points // 2)[::-1]
x1 = 0.5 + 0.3 * np.cos(theta)
y1 = 0.5 + 0.3 * np.sin(theta)
x2 = np.full(n_points // 2, 0.5)
y2 = np.linspace(0.5, 0.8, n_points // 2)
x = np.concatenate((x1[:-1], x2))
y = np.concatenate((y1[:-1], y2))
templates_raw[9] = np.column_stack((x[:n_points], y[:n_points]))

# State variables
state = 'idle'
normalized_overlay = None  # Store visualization of normalized stroke
trajectory = []
prev_tip = None
thumb_folded = False
recognized_number = ""
writing_status = ""
scores_text = ""
pen_gesture_frames = 0
overlay = None
MOVE_THRESHOLD = 5
GESTURE_CONFIRM_FRAMES = 10  # more frames for stability
DTW_THRESHOLD = 3.0  # tune this based on testing

cap = cv2.VideoCapture(0)

while cap.isOpened():
    success, image = cap.read()
    if not success:
        continue

    # Mirror the image
    image = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
    image.flags.writeable = False
    results = hands.process(image)
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    h, w, _ = image.shape

    if overlay is None or overlay.shape[:2] != (h, w):
        overlay = np.zeros((h, w, 3), np.uint8)

    # Blend normalized overlay if present
    # Simplified: We just draw directly on 'overlay' in the reset block, so standard blending works.
    
    # Overlay trajectory
    image = cv2.addWeighted(image, 0.8, overlay, 0.2, 0)

    if results.multi_hand_landmarks:
        for hand_idx, hand_lms in enumerate(results.multi_hand_landmarks):
            mp_draw.draw_landmarks(image, hand_lms, mp_hands.HAND_CONNECTIONS)
            landmarks = hand_lms.landmark
            hand_label = results.multi_handedness[hand_idx].classification[0].label if results.multi_handedness and len(results.multi_handedness) > hand_idx else "Unknown"

            is_pen = is_pen_gesture(landmarks, hand_label)
            # Debug: compute components for display/reasoning
            thumb_ext = is_thumb_extended(landmarks, hand_label)
            index_ext = is_index_extended_up(landmarks)
            middle_c = is_finger_curled(landmarks, 9, 10, 11, 12)
            ring_c = is_finger_curled(landmarks, 13, 14, 15, 16)
            pinky_c = is_finger_curled(landmarks, 17, 18, 19, 20)
            if not is_pen and pen_gesture_frames > 0:
                print(f"Pen detection failed after {pen_gesture_frames} frames: thumb_ext={thumb_ext}, index_ext={index_ext}, middle_c={middle_c}, ring_c={ring_c}, pinky_c={pinky_c}")
            if is_pen:
                pen_gesture_frames += 1
            else:
                pen_gesture_frames = 0
            # On-screen debug (yellow text, bottom-left) when attempting detection or in writing
            if pen_gesture_frames > 0 or state != 'idle':
                debug_text = f"Pen:{is_pen} T:{thumb_ext} I:{index_ext} M:{middle_c} R:{ring_c} P:{pinky_c}"
                cv2.putText(image, debug_text, (10, h - 120), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

            if pen_gesture_frames >= GESTURE_CONFIRM_FRAMES and state == 'idle':
                state = 'writing_active'
                trajectory = []
                prev_tip = None
                thumb_folded = False
                writing_status = "Start Writing"
                scores_text = "" # Clear old scores/visualization on NEW start
                overlay = np.zeros((h, w, 3), np.uint8) # Clear old trajectory on NEW start
                print("Entered writing mode")
            elif pen_gesture_frames >= GESTURE_CONFIRM_FRAMES and state == 'paused':
                state = 'writing_active'
                writing_status = "Resume Writing"
                print("Resumed writing mode")

            if state == 'writing_active' or state == 'paused':
                thumb_ext = is_thumb_extended(landmarks, hand_label)
                index_ext = is_index_extended_up(landmarks)
                if state == 'writing_active':
                    writing_status = "Writing"
                    tip_pos = [int(landmarks[8].x * w), int(landmarks[8].y * h)]
                    if prev_tip is not None:
                        dist = np.linalg.norm(np.array(tip_pos) - np.array(prev_tip))
                        if dist > MOVE_THRESHOLD:
                            cv2.line(overlay, tuple(prev_tip), tuple(tip_pos), (0, 0, 255), 3)
                            trajectory.append(tip_pos)
                    else:
                        trajectory.append(tip_pos)
                    prev_tip = tip_pos
                    if not thumb_ext:
                        state = 'paused'
                        thumb_folded = True
                        writing_status = "Pause Writing"
                        print("Paused writing")
                        pass

                else:
                    writing_status = "Paused"
                    # Silently track tip position during pause to avoid jump lines on resume, but no drawing or trajectory update
                    tip_pos = [int(landmarks[8].x * w), int(landmarks[8].y * h)]
                    prev_tip = tip_pos

                # Common closing check
                if thumb_folded and not index_ext:
                    # Recognize
                    if len(trajectory) > 5:
                        user_points = normalize_stroke(trajectory)
                        if len(user_points) > 1:
                            user_res = resample_stroke(user_points, 64)
                            dists = {}
                            min_dist = float('inf')
                            best_digit = -1
                            for d in range(10):
                                temp_raw = templates_raw[d]
                                temp_norm = normalize_stroke(temp_raw)
                                temp_res = resample_stroke(temp_norm, 64)
                                dist = dtw_distance(user_res, temp_res)
                                dists[d] = dist
                                if dist < min_dist:
                                    min_dist = dist
                                    best_digit = d
                            # Set scores text for display (top 5 lowest distances)
                            sorted_dists = sorted(dists.items(), key=lambda x: x[1])[:5]
                            scores_text = " | ".join([f"{d}:{dist:.1f}" for d, dist in sorted_dists])
                            print(f"Scores (top 5): {scores_text}")
                            if min_dist < DTW_THRESHOLD:
                                recognized_number = str(best_digit)
                                print(f"Recognized number: {recognized_number}, best dist: {min_dist}")
                            else:
                                recognized_number = "?"
                                print(f"No match, best dist: {min_dist}")
                    # Reset
                    state = 'idle'
                    trajectory = []
                    prev_tip = None
                    thumb_folded = False
                    # Do not clear overlay:
                    # overlay = np.zeros((h, w, 3), np.uint8) 
                    
                    # Visualize normalized path (draw on overlay in different color, scaled to visible area)
                    if 'user_points' in locals() and len(user_points) > 1:
                        # user_points are normalized (centered at 0, max radius 1). Scale to fit screen center or corner.
                        # Let's put it in top-left or center, scaled up.
                        scale = 100
                        offset_x, offset_y = w // 2, h // 2
                        
                        if 'user_res' in locals():
                            res_pts_viz = (user_res * scale + [offset_x, offset_y]).astype(int)
                            # Draw lines between resampled points, skipping jumps (green line)
                            for i in range(len(res_pts_viz) - 1):
                                 if np.linalg.norm(res_pts_viz[i] - res_pts_viz[i+1]) < 50: # Threshold for viz jump
                                    cv2.line(overlay, tuple(res_pts_viz[i]), tuple(res_pts_viz[i+1]), (0, 255, 0), 2)
                            
                            # Draw dots (blue)
                            for pt in res_pts_viz:
                                cv2.circle(overlay, tuple(pt), 2, (255, 0, 0), -1)

                    writing_status = "End Writing"
                    scores_text = ""
                    
                    print("Exited writing mode")

    # Display recognized number
    cv2.putText(image, f"Number: {recognized_number}", (w - 200, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Display writing status
    cv2.putText(image, writing_status, (10, h - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    cv2.putText(image, scores_text, (w - 400, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)  # Top 5 scores below number

    cv2.imshow('Hand Air Writing App', image)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
