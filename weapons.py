import math
import pygame as p
import settings
import assets
import player

# 사용할 무기 : bullet, beam, thermo ball, boomerang, spark, cryo ball
WEAPONS = ["bullet", "beam", "thermo_ball", "boomerang", "spark", "cryo_ball"]
current_weapon = "bullet"

# 발사한 불렛 목록 (발사 전에는 비어 있어 불렛이 보이지 않음)
bullets = []

# 첫 발은 대기 없이 발사할 수 있도록 설정
last_shoot_time = -settings.WEAPON_TYPES["bullet"]["delay"]

# 불렛 위치
bullet_x = 400
bullet_y = 500

# 발사한 빔 목록과 7연발 진행 상태
beams = []
beam_angles = []
beam_shot_index = 0

# 첫 7연발은 대기 없이 시작
last_beam_shot_time = -settings.WEAPON_TYPES["beam"]["delay"]

# 발사한 테르모 볼 목록과 3연발 진행 상태
thermo_balls = []
thermo_ball_angles = []
thermo_ball_shot_index = 0

# 첫 3연발은 대기 없이 시작
last_thermo_ball_shot_time = -settings.WEAPON_TYPES["thermo_ball"]["delay"]

# 발사한 부메랑 목록과 마지막 발사 시간
boomerangs = []
last_boomerang_shoot_time = -settings.WEAPON_TYPES["boomerang"]["delay"]

# 발사한 스파크 목록과 4연발 진행 상태
sparks = []
spark_angles = []
spark_shot_index = 0

# 첫 4연발은 대기 없이 시작
last_spark_shot_time = -settings.WEAPON_TYPES["spark"]["delay"]

# 발사한 크라이오 볼 목록과 마지막 발사 시간
cryo_balls = []
last_cryo_ball_shoot_time = -settings.WEAPON_TYPES["cryo_ball"]["delay"]

# 크라이오 볼 발사 키 상태
cryo_ball_key_pressed = False

# 크라이오 볼 페이드아웃 시간
CRYO_BALL_FADE_DURATION = 150

# 다시 시작할 때 무기 상태를 처음으로 되돌림
# (enemies 모듈도 같은 목록을 쓰므로 목록은 새로 만들지 않고 비움)
def reset() :
    global current_weapon, last_shoot_time
    global beam_angles, beam_shot_index, last_beam_shot_time
    global thermo_ball_angles, thermo_ball_shot_index, last_thermo_ball_shot_time
    global last_boomerang_shoot_time
    global spark_angles, spark_shot_index, last_spark_shot_time
    global last_cryo_ball_shoot_time, cryo_ball_key_pressed

    current_weapon = "bullet"

    for shots in (bullets, beams, thermo_balls, boomerangs, sparks, cryo_balls) :
        shots.clear()

    beam_angles = []
    beam_shot_index = 0
    thermo_ball_angles = []
    thermo_ball_shot_index = 0
    spark_angles = []
    spark_shot_index = 0

    now = settings.game_time
    last_shoot_time = now - settings.WEAPON_TYPES["bullet"]["delay"]
    last_beam_shot_time = now - settings.WEAPON_TYPES["beam"]["delay"]
    last_thermo_ball_shot_time = now - settings.WEAPON_TYPES["thermo_ball"]["delay"]
    last_boomerang_shoot_time = now - settings.WEAPON_TYPES["boomerang"]["delay"]
    last_spark_shot_time = now - settings.WEAPON_TYPES["spark"]["delay"]
    last_cryo_ball_shoot_time = now - settings.WEAPON_TYPES["cryo_ball"]["delay"]
    cryo_ball_key_pressed = False

# A, S 키로 무기 변경
def change_weapon(key) :
    global current_weapon
    global beam_angles, beam_shot_index
    global thermo_ball_angles, thermo_ball_shot_index
    global spark_angles, spark_shot_index
    global cryo_ball_key_pressed

    weapon_index = WEAPONS.index(current_weapon)

    if key == p.K_a and weapon_index > 0 :
        new_index = weapon_index - 1

    elif key == p.K_s and weapon_index < len(WEAPONS) - 1 :
        new_index = weapon_index + 1

    else :
        return

    old_weapon = current_weapon
    current_weapon = WEAPONS[new_index]
    assets.weapon_change_sound.play()

    # 크라이오 볼 사용 중 무기를 바꾸면 페이드아웃 시작
    if old_weapon == "cryo_ball" :
        cryo_ball_key_pressed = False
        now = settings.game_time

        for ball in cryo_balls :
            if "fade_start" not in ball :
                ball["fade_start"] = now

        player.speaking = False

    # 진행 중이던 연사 취소
    beam_angles = []
    beam_shot_index = 0

    thermo_ball_angles = []
    thermo_ball_shot_index = 0

    spark_angles = []
    spark_shot_index = 0

    # 테르모 볼과 스파크의 연사 중 이동 제한 해제
    if old_weapon in ("thermo_ball", "spark") :
        player.speaking = False

# 무기 사용 키
def weapon(keys) :
    if current_weapon == "bullet" :
        shoot_bullet(keys)
    elif current_weapon == "beam" :
        shoot_beam(keys)
    elif current_weapon == "thermo_ball" :
        shoot_thermo_ball(keys)
    elif current_weapon == "boomerang" :
        shoot_boomerang(keys)
    elif current_weapon == "spark" :
        shoot_spark(keys)
    elif current_weapon == "cryo_ball" :
        shoot_cryo_ball(keys)

# 기존 불렛 발사
def shoot_bullet(keys) :
    global last_shoot_time

    if keys[p.K_i] or keys[p.K_k] :
        now = settings.game_time
        if now - last_shoot_time >= settings.WEAPON_TYPES["bullet"]["delay"] :

            assets.bullet_sound.play()

            # player 모듈에서 현재 제트 위치와 부스트 높이를 읽음
            bullet_rect = assets.bullet.get_rect()
            bullet_rect.center = (int(player.jet_x), int(player.jet_y - player.boost_y - 35))
            bullets.append(bullet_rect)
            last_shoot_time = now

# 빔은 한 번 시작하면 키를 떼어도 7발을 끝까지 발사
def shoot_beam(keys) :
    global beam_angles, beam_shot_index
    global last_beam_shot_time

    now = settings.game_time

    # 7번째 발을 쏜 뒤 0.75초가 지나야 다음 7연발 시작
    if beam_shot_index >= len(beam_angles) :
        if now - last_beam_shot_time < settings.WEAPON_TYPES["beam"]["delay"] :
            return

        if keys[p.K_i] :
            # 왼쪽에서 오른쪽 순서
            beam_angles = settings.BEAM_ANGLES[:]
        elif keys[p.K_k] :
            # 오른쪽에서 왼쪽 순서
            beam_angles = settings.BEAM_ANGLES[::-1]
        else :
            return

        beam_shot_index = 0
        last_beam_shot_time = now - settings.BEAM_SHOT_INTERVAL

    # 게임을 멈추지 않고 일정 간격으로 한 발씩 발사
    if now - last_beam_shot_time >= settings.BEAM_SHOT_INTERVAL :
        angle = beam_angles[beam_shot_index]
        angle_radians = math.radians(angle)

        # 각도에 따라 가로와 세로 이동 속도 계산
        # 0도는 위쪽, 음수는 왼쪽 위, 양수는 오른쪽 위
        speed_x = settings.BEAM_SPEED * math.sin(angle_radians)
        speed_y = -settings.BEAM_SPEED * math.cos(angle_radians)

        # 이동 각도와 관계없이 회전하지 않은 같은 이미지 사용
        beam_image = assets.beam
        beam_rect = beam_image.get_rect()
        beam_rect.center = (int(player.jet_x), int(player.jet_y - player.boost_y - 35))

        # 각 빔의 이미지, 위치, 이동 속도, 발사 시간을 함께 보관
        beams.append({
            "image" : beam_image,
            "rect" : beam_rect,
            "x" : beam_rect.centerx,
            "y" : beam_rect.centery,
            "speed_x" : speed_x,
            "speed_y" : speed_y,
            "shoot_time" : now
        })

        # 한 발이 발사될 때마다 효과음을 0.15초간 재생
        assets.beam_sound.play(maxtime=settings.BEAM_SOUND_DURATION)

        beam_shot_index += 1
        last_beam_shot_time = now

# 테르모 볼은 한 번 시작하면 키를 떼어도 3발을 끝까지 발사
def shoot_thermo_ball(keys) :
    global thermo_ball_angles, thermo_ball_shot_index
    global last_thermo_ball_shot_time

    now = settings.game_time

    # 3번째 발을 쏜 뒤 0.05초가 지나야 다음 3연발 시작
    if thermo_ball_shot_index >= len(thermo_ball_angles) :
        if now - last_thermo_ball_shot_time < settings.WEAPON_TYPES["thermo_ball"]["delay"] :
            return

        player.speaking = False

        if keys[p.K_i] :
            # 중앙, 왼쪽, 오른쪽 순서
            thermo_ball_angles = settings.THERMO_BALL_ANGLES[:]
        elif keys[p.K_k] :
            # 중앙, 오른쪽, 왼쪽 순서
            thermo_ball_angles = settings.THERMO_BALL_ANGLES2[:]
        else :
            return

        thermo_ball_shot_index = 0
        last_thermo_ball_shot_time = now - settings.THERMO_BALL_SHOT_INTERVAL

    # 4연발이 끝날 때까지 점프 불가, 좌우 이동 감속
    player.speaking = True

    # 게임을 멈추지 않고 일정 간격으로 한 발씩 발사
    if now - last_thermo_ball_shot_time >= settings.THERMO_BALL_SHOT_INTERVAL :
        angle2 = thermo_ball_angles[thermo_ball_shot_index]
        angle_radians2 = math.radians(angle2)

        # 각도에 따라 가로와 세로 이동 속도 계산
        # 0도는 위쪽, 음수는 왼쪽 위, 양수는 오른쪽 위
        speed_x2 = settings.THERMO_BALL_SPEED * math.sin(angle_radians2)
        speed_y2 = -settings.THERMO_BALL_SPEED * math.cos(angle_radians2)

        # 이동 방향에 맞는 두 프레임 중 첫 번째 이미지로 발사
        if angle2 < 0 :
            frames = assets.thermo_ball_left_frames
        elif angle2 > 0 :
            frames = assets.thermo_ball_right_frames
        else :
            frames = assets.thermo_ball_middle_frames
        thermo_ball_image = frames[0]
        thermo_ball_rect = thermo_ball_image.get_rect()
        thermo_ball_rect.center = (int(player.jet_x), int(player.jet_y - player.boost_y - 35))

        # 각 테르모 볼의 방향별 프레임, 위치, 이동 속도, 발사 시간을 보관
        thermo_balls.append({
            "frames" : frames,
            "image" : thermo_ball_image,
            "rect" : thermo_ball_rect,
            "x" : thermo_ball_rect.centerx,
            "y" : thermo_ball_rect.centery,
            "speed_x" : speed_x2,
            "speed_y" : speed_y2,
            "shoot_time" : now
        })

        # 첫 번째 탄환이 발사될 때만 효과음 재생
        if thermo_ball_shot_index == 0 :
            assets.thermo_ball_sound.play(maxtime=settings.THERMO_BALL_SOUND_DURATION)

        thermo_ball_shot_index += 1
        last_thermo_ball_shot_time = now

# 부메랑은 i/k 모두 같은 동작으로 한 발씩 발사
def shoot_boomerang(keys) :
    global last_boomerang_shoot_time

    if not (keys[p.K_i] or keys[p.K_k]) :
        return

    now = settings.game_time
    if now - last_boomerang_shoot_time < settings.WEAPON_TYPES["boomerang"]["delay"] :
        return

    # 부메랑 발사음
    assets.boomerang_sound.play()
    assets.boomerang_spinning_sound.play()

    # 관성으로 남은 아주 작은 속도는 정지로 판단
    if keys[p.K_j] and not keys[p.K_l] :
        angle3 = -45
    elif keys[p.K_l] and not keys[p.K_j] :
        angle3 = 45
    else :
        angle3 = 0

    angle_radians3 = math.radians(angle3)
    boomerang_image = assets.boomerang_frames[0]
    boomerang_rect = boomerang_image.get_rect()
    boomerang_rect.center = (int(player.jet_x), int(player.jet_y - player.boost_y - 35))

    # 발사 지점과 방향을 저장하여 같은 경로로 돌아오도록 설정
    boomerangs.append({
        "image" : boomerang_image,
        "rect" : boomerang_rect,
        "start_x" : boomerang_rect.centerx,
        "start_y" : boomerang_rect.centery,
        "direction_x" : math.sin(angle_radians3),
        "direction_y" : -math.cos(angle_radians3),
        "distance" : 0,
        "speed" : settings.BOOMERANG_SPEED,
        "shoot_time" : now
    })
    last_boomerang_shoot_time = now

# 스파크는 한 번 시작하면 키를 떼어도 4발을 끝까지 발사
def shoot_spark(keys) :
    global spark_angles, spark_shot_index
    global last_spark_shot_time

    now = settings.game_time

    # 4번째 발을 쏜 뒤 0.05초가 지나야 다음 4연발 시작
    if spark_shot_index >= len(spark_angles) :
        if now - last_spark_shot_time < settings.WEAPON_TYPES["spark"]["delay"] :
            return

        player.speaking = False

        if keys[p.K_i] :
            # 시계 방향
            spark_angles = settings.SPARK_ANGLES[:]
        elif keys[p.K_k] :
            # 반시계 방향
            spark_angles = settings.SPARK_ANGLES2[:]
        else :
            return

        spark_shot_index = 0
        last_spark_shot_time = now - settings.SPARK_SHOT_INTERVAL

    # 4연발이 끝날 때까지 점프 불가, 좌우 이동 감속
    player.speaking = True

    # 게임을 멈추지 않고 일정 간격으로 한 발씩 발사
    if now - last_spark_shot_time >= settings.SPARK_SHOT_INTERVAL :
        angle4 = spark_angles[spark_shot_index]
        angle_radians4 = math.radians(angle4)

        # 각도에 따라 가로와 세로 이동 속도 계산
        # 0도는 위쪽, 음수는 왼쪽 위, 양수는 오른쪽 위
        speed_x4 = settings.SPARK_SPEED * math.sin(angle_radians4)
        speed_y4 = -settings.SPARK_SPEED * math.cos(angle_radians4)

        # 이동 각도와 관계없이 회전하지 않은 같은 이미지 사용
        spark_image = assets.spark
        spark_rect = spark_image.get_rect()
        spark_rect.center = (int(player.jet_x), int(player.jet_y - player.boost_y - 35))

        # 각 빔의 이미지, 위치, 이동 속도, 발사 시간을 함께 보관
        sparks.append({
            "image" : spark_image,
            "rect" : spark_rect,
            "x" : spark_rect.centerx,
            "y" : spark_rect.centery,
            "speed_x4" : speed_x4,
            "speed_y4" : speed_y4,
            "shoot_time" : now
        })

        # 한 발이 발사될 때마다 효과음을 0.05초간 재생
        assets.spark_sound.play(maxtime=settings.SPARK_SOUND_DURATION)

        spark_shot_index += 1
        last_spark_shot_time = now

# 크라이오 볼 발사
def shoot_cryo_ball(keys) :
    global last_cryo_ball_shoot_time, cryo_ball_key_pressed

    now = settings.game_time
    key_down = keys[p.K_i] or keys[p.K_k]

    if not key_down :
        cryo_ball_key_pressed = False
        player.speaking = False

        # 발사된 모든 탄환의 페이드아웃 시작
        for ball in cryo_balls :
            if "fade_start" not in ball :
                ball["fade_start"] = now

        return

    player.speaking = True

    # 키를 처음 눌렀을 때만 효과음 재생
    if not cryo_ball_key_pressed :
        assets.cryo_ball_sound.play()
        cryo_ball_key_pressed = True

    # 기존 발사 간격 유지
    if now - last_cryo_ball_shoot_time < settings.WEAPON_TYPES["cryo_ball"]["delay"] :
        return

    cryo_ball_image = assets.cryo_ball_frames[0]
    cryo_ball_rect = cryo_ball_image.get_rect()
    cryo_ball_rect.center = (int(player.jet_x), int(player.jet_y - player.boost_y - 35))

    cryo_balls.append({
        "image" : cryo_ball_image,
        "rect" : cryo_ball_rect,
        "x" : cryo_ball_rect.centerx,
        "y" : cryo_ball_rect.centery,
        "speed" : settings.CRYO_BALL_SPEED,
        "shoot_time" : now
    })

    last_cryo_ball_shoot_time = now

# 발사된 불렛은 키 입력이나 제트 이동과 관계없이 계속 상승
def update_bullets() : 
    for bullet_rect in bullets :
        bullet_rect.y -= settings.BULLET_SPEED

    # 화면 위로 사라진 총알은 제거
    bullets[:] = [bullet_rect for bullet_rect in bullets if bullet_rect.bottom > 0]


# 각 빔은 발사할 때 정해진 각도 방향으로 직진
def update_beams() :
    now = settings.game_time

    for beam in beams :
        # 소수점 위치를 따로 보관하여 작은 이동량도 누적
        beam["x"] += beam["speed_x"]
        beam["y"] += beam["speed_y"]
        beam["rect"].center = (round(beam["x"]), round(beam["y"]))

    # 각 빔은 자신의 발사 시점에서 0.3초가 지나면 제거
    beams[:] = [beam for beam in beams if now - beam["shoot_time"] < settings.BEAM_LIFETIME]

# 각 테르모 볼은 발사할 때 정해진 각도 방향으로 직진 + 이미지 변경
def update_thermo_balls() : 
    now = settings.game_time

    # 각 탄환은 자신의 발사 시점에서 0.325초가 지나면 제거
    thermo_balls[:] = [
        ball for ball in thermo_balls
        if now - ball["shoot_time"] < settings.THERMO_BALL_LIFETIME
    ]

    for ball in thermo_balls :
        # 발사 시점부터 일정 간격으로 방향별 두 이미지를 반복 표시
        elapsed = now - ball["shoot_time"]
        frame_index = (elapsed // settings.THERMO_BALL_FRAME_INTERVAL) % len(ball["frames"])
        ball["image"] = ball["frames"][frame_index]

        # 소수점 위치를 누적하고 이미지가 바뀌어도 중심 위치를 유지
        ball["x"] += ball["speed_x"]
        ball["y"] += ball["speed_y"]
        ball["rect"] = ball["image"].get_rect()
        ball["rect"].center = (round(ball["x"]), round(ball["y"]))

# 부메랑은 이미지 변경과 왕복 이동
def update_boomerangs() :
    now = settings.game_time
    screen_rect = p.Rect(0, 0, settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)

    for boomerang in boomerangs :
        # 0.03초마다 다음 이미지로 변경하고, 8번 다음에는 다시 1번 표시
        elapsed2 = now - boomerang["shoot_time"]
        frame_index2 = (elapsed2 // settings.BOOMERANG_FRAME_INTERVAL) % len(assets.boomerang_frames)
        boomerang["image"] = assets.boomerang_frames[frame_index2]

        # 속도가 양수이면 나아가고, 0을 지나 음수가 되면 되돌아옴
        previous_speed = boomerang["speed"]
        boomerang["speed"] = max(-settings.BOOMERANG_SPEED, previous_speed - settings.BOOMERANG_ACCELERATION)

        # 이전 속도와 현재 속도의 평균으로 이동하여 부드럽게 방향 전환
        # 거리가 음수가 되어도 계속 이동하므로 발사 지점을 지나갈 수 있음
        boomerang["distance"] += (previous_speed + boomerang["speed"]) / 2

        x = boomerang["start_x"] + boomerang["direction_x"] * boomerang["distance"]
        y = boomerang["start_y"] + boomerang["direction_y"] * boomerang["distance"]
        boomerang["rect"] = boomerang["image"].get_rect()
        boomerang["rect"].center = (round(x), round(y))

    # 발사 지점을 지난 뒤 이미지 전체가 화면 밖으로 나갔을 때만 제거
    boomerangs[:] = [
        boomerang for boomerang in boomerangs
        if boomerang["distance"] >= 0 or screen_rect.colliderect(boomerang["rect"])
    ]

# 각 스파크는 발사할 때 정해진 각도 방향으로 직진
def update_sparks() :
    now = settings.game_time

    for spark in sparks :
        # 소수점 위치를 따로 보관하여 작은 이동량도 누적
        spark["x"] += spark["speed_x4"]
        spark["y"] += spark["speed_y4"]
        spark["rect"].center = (round(spark["x"]), round(spark["y"]))

    # 각 스파크는 자신의 발사 시점에서 0.2초가 지나면 제거
    sparks[:] = [spark for spark in sparks if now - spark["shoot_time"] < settings.SPARK_LIFETIME]

# 크라이오 볼은 키를 누르고 있을 때 탄이 유지되지만 키를 뗴면 탄이 투명해지다가 증발
def update_cryo_balls() :
    now = settings.game_time

    for ball2 in cryo_balls :
        elapsed3 = now - ball2["shoot_time"]
        frame_index3 = (elapsed3 // settings.THERMO_BALL_FRAME_INTERVAL) % len(assets.cryo_ball_frames)

        ball2["image"] = assets.cryo_ball_frames[frame_index3].copy()

        # 페이드아웃 중이면 투명도 감소
        if "fade_start" in ball2 :
            fade_elapsed = now - ball2["fade_start"]
            alpha = max(0, 255 - int(255 * fade_elapsed / CRYO_BALL_FADE_DURATION))
            ball2["image"].set_alpha(alpha)

        ball2["y"] -= ball2["speed"]
        ball2["rect"] = ball2["image"].get_rect()
        ball2["rect"].center = (round(ball2["x"]), round(ball2["y"]))

    # 기존 1000ms 수명과 페이드아웃 시간 모두 적용
    cryo_balls[:] = [
        ball2 for ball2 in cryo_balls
        if now - ball2["shoot_time"] < settings.CRYO_BALL_LIFETIME
        and (
            "fade_start" not in ball2
            or now - ball2["fade_start"] < CRYO_BALL_FADE_DURATION
        )
    ]