import pygame as p
import settings
import assets

# 제트 상태는 이 파일에서 관리
# 다른 파일에서는 player.jet_x처럼 모듈 이름을 붙여 현재 값을 읽음

# 게임을 처음 시작하거나 다시 시작할 때 제트 상태를 초기화
def reset() :
    global jet_x, jet_y, jet_speed
    global dash_trails, dash_trail_time, dash_sound_played, dash_trail_last_time
    global boost_y, boost_speed, boosting, can_boost, boost_land_time
    global speaking, hp, hit_time

    jet_x = 400
    jet_y = 525
    jet_speed = 0

    dash_sound_played = False
    dash_trail_last_time = -40
    dash_trails = []
    dash_trail_time = 180
    boost_y = 0
    boost_speed = 0
    boosting = False
    can_boost = True
    boost_land_time = 0

    # 스파크 4연발 중인지 여부 (weapons 모듈에서 갱신)
    speaking = False

    # 체력과 마지막으로 맞은 시간 (처음에는 무적이 아니도록 설정)
    hp = settings.JET_HP
    hit_time = -settings.JET_INVINCIBLE_DURATION

reset()


# 맞은 직후 일정 시간 동안 무적
def is_invincible() :
    return settings.game_time - hit_time < settings.JET_INVINCIBLE_DURATION


# 적이나 적 탄환에 맞으면 체력 1 감소 (무적 중이면 무시)
def take_hit() :
    global hp, hit_time

    if is_invincible() or hp <= 0 :
        return False

    hp -= 1
    hit_time = settings.game_time
    assets.jet_hit_sound.play()
    return True


# 무적 동안은 제트를 깜빡이게 그림
def is_visible() :
    if not is_invincible() :
        return True
    return (settings.game_time // settings.JET_BLINK_INTERVAL) % 2 == 0


# 현재 제트 이미지와 화면 위치 (부스트 높이를 빼줌)
def get_jet_rect(image) :
    return image.get_rect(center = (int(jet_x), int(jet_y - boost_y)))


# 현재 상태에 맞는 제트 이미지
def get_jet_image() :
    # 상승하는 중에만 불꽃 방출
    if boosting and boost_speed > 0 :
        if (settings.game_time // settings.BOOST_INTERVAL) % 2 == 0 :
            return assets.jet_boost1
        else :
            return assets.jet_boost2

    return assets.jet_normal


# 이동, 대시 키
def move_and_dash(keys) :
    global jet_x, jet_speed
    global dash_sound_played, dash_trail_last_time

    old_x = jet_x

    if speaking :
        speed = settings.SPEAKING_SPEED
    elif keys[p.K_z] :
        speed = settings.DASH_SPEED
    else :
        speed = settings.NORMAL_SPEED

    if keys[p.K_j] and not keys[p.K_l] :
        jet_speed -= speed
    elif keys[p.K_l] and not keys[p.K_j] :
        jet_speed += speed

    jet_speed *= 0.75

    # 제트 이동
    jet_x += jet_speed

    # 화면 밖으로 나가지 못하게 하기
    jet_x = max(15, min(settings.SCREEN_WIDTH - 15, jet_x))

    # 실제로 대시하며 움직이는지 확인
    dash_moving = (
        keys[p.K_z]
        and not speaking
        and abs(jet_x - old_x) >= 1.0
    )

    if dash_moving :
        if not dash_sound_played :
            assets.dash_sound.play()
            dash_sound_played = True

        # 25ms 간격으로 잔상 생성
        if settings.game_time - dash_trail_last_time >= 25 :
            create_dash_trail()
            dash_trail_last_time = settings.game_time

    else :
        dash_sound_played = False


# 대시 잔상 생성
def create_dash_trail() :
    global dash_trails

    image = get_jet_image().copy()
    image.set_alpha(120)

    dash_trails.append({
        "image" : image,
        "rect" : get_jet_rect(image),
        "time" : settings.game_time
    })


# 대시 잔상 갱신
def update_dash_trails() :
    global dash_trails

    dash_trails = [
        trail for trail in dash_trails
        if settings.game_time - trail["time"] < dash_trail_time
    ]


# 대시 잔상 그리기
def draw_dash_trails(screen) :
    for trail in dash_trails :
        elapsed = settings.game_time - trail["time"]
        alpha = int(120 * (1 - elapsed / dash_trail_time))

        image = trail["image"].copy()
        image.set_alpha(max(0, alpha))

        screen.blit(image, trail["rect"])


# 부스트(점프) 키
def boost(keys) :
    global boost_y, boost_speed, boosting, can_boost, boost_land_time

    # 부스트를 끝낸 뒤 부스트 딜레이 기다리기
    if not can_boost and not boosting :
        if settings.game_time - boost_land_time >= settings.BOOST_DELAY :
            can_boost = True

    # 부스트가 가능하다면 즉시 부스트 (연사 무기 사용 중에는 부스트 불가능)
    if keys[p.K_x] and can_boost and not speaking :
        boosting = True
        can_boost = False
        boost_speed = settings.BOOST_POWER
        assets.boost_sound.play()

    # 부스트를 사용한 상태라면 갱신
    if boosting :
        boost_y += boost_speed
        boost_speed -= settings.GRAVITY

        # 부스트가 끝나면 딜레이 시작
        if boost_y <= 0 :
            boost_y = 0
            boost_speed = 0
            boosting = False
            boost_land_time = settings.game_time


# 제트의 충돌 판정용 이미지와 히트박스
def get_jet_hitbox(image) :
    rect = get_jet_rect(image)

    width = max(1, int(rect.width * settings.JET_HITBOX_SCALE))
    height = max(1, int(rect.height * settings.JET_HITBOX_SCALE))

    hitbox_image = p.transform.scale(image, (width, height))
    hitbox_rect = hitbox_image.get_rect(center = rect.center)

    return hitbox_image, hitbox_rect