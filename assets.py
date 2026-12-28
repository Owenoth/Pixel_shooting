import os
import pygame as p
import settings


# 실행하는 위치가 달라도 이 파일 옆의 Sprites 폴더를 찾도록 설정
SPRITE_FOLDER = os.path.join(os.path.dirname(__file__), "Sprites")
SOUND_FOLDER = os.path.join(os.path.dirname(__file__), "Sound_effects")


# 이미지마다 충돌 판정용 마스크를 한 번만 만들어 보관
mask_cache = {}

# 투명한 부분을 제외한 실제 그림 모양으로 충돌을 판정하기 위한 마스크
def get_mask(surface) :
    mask = mask_cache.get(surface)
    if mask is None :
        mask = p.mask.from_surface(surface)
        mask_cache[surface] = mask
    return mask


# 이미지를 모두 같은 비율로 축소
def load_sprite(filename) :
    path = os.path.join(SPRITE_FOLDER, filename)
    sprite = p.image.load(path).convert_alpha()
    return p.transform.scale(sprite, (sprite.get_width() // 3, sprite.get_height() // 3))


# convert_alpha()를 사용하므로 메인 파일에서 화면을 만든 뒤 호출
def load_images() :
    global jet_normal, jet_boost1, jet_boost2
    global bullet, gold_bullet, beam, super_beam
    global thermo_ball_middle_frames, thermo_ball_left_frames, thermo_ball_right_frames
    global boomerang, boomerang_frames, bigmerang, spark, spark_barrier, cryo_ball, cryo_ball_frames, cryo_crystal
    global weapon_hud_images, hp_images
    global score_image, score_number_images, background_star_image
    global game_over_image, the_pixel_shooting_image, press_x_to_start_image
    global ranking_character_images, ranking_rank_images
    global ranking_title_image, your_score_image, new_high_score_image, pause_image

    # 배경 별 이미지
    background_star_image = load_sprite("Background_star.png")

    # 제트 이미지
    jet_normal = load_sprite("Jet.png")
    jet_boost1 = load_sprite("Jet_boost1.png")
    jet_boost2 = load_sprite("Jet_boost2.png")

    # 무기 이미지
    bullet = load_sprite("Bullet.png")
    gold_bullet = load_sprite("Gold_bullet.png")
    beam = load_sprite("Beam.png")
    super_beam = load_sprite("Super_beam.png")
    # 테르모 볼 이미지 3방향 당 각각 2장을 순서대로 불러오기
    thermo_ball_middle_frames = []
    for number in range(1, 3) : 
        thermo_ball_middle_frames.append(load_sprite("Thermo_ball_middle" + str(number) + ".png"))
    thermo_ball_left_frames = []
    for number in range(1, 3) : 
        thermo_ball_left_frames.append(load_sprite("Thermo_ball_left" + str(number) + ".png"))
    thermo_ball_right_frames = []
    for number in range(1, 3) : 
        thermo_ball_right_frames.append(load_sprite("Thermo_ball_right" + str(number) + ".png"))
    # 부메랑 이미지 8장을 순서대로 불러오기
    boomerang_frames = []
    for number in range(1, 9) :
        boomerang_frames.append(load_sprite("Boomerang" + str(number) + ".png"))
    boomerang = boomerang_frames[0]
    bigmerang = load_sprite("Bigmerang1.png")
    spark = load_sprite("Spark.png")
    spark_barrier = load_sprite("Spark_barrier.png")
    cryo_ball_frames = []
    for number in range(1, 3) :
        cryo_ball_frames.append(load_sprite("Cryo_ball" + str(number) + ".png"))
    cryo_ball = cryo_ball_frames[0]
    cryo_crystal = load_sprite("Cryo_crystal1.png")

    # 무기 HUD 이미지
    weapon_hud_images = {
        "bullet" : (load_sprite("Bullet.png"), load_sprite("Weapon_1.png")),
        "beam" : (load_sprite("Beam.png"), load_sprite("Weapon_2.png")),
        "thermo_ball" : (load_sprite("Thermo_ball_middle1.png"), load_sprite("Weapon_3.png")),
        "boomerang" : (load_sprite("Boomerang1.png"), load_sprite("Weapon_4.png")),
        "spark" : (load_sprite("Spark.png"), load_sprite("Weapon_5.png")),
        "cryo_ball" : (load_sprite("Cryo_ball1.png"), load_sprite("Weapon_6.png"))
    }

    # HUD 이미지 투명도
    for weapon_image, text_image in weapon_hud_images.values() :
        weapon_image.set_alpha(150)
        text_image.set_alpha(150)

    # 체력 이미지
    hp_images = []
    for number in range(3, -1, -1) :
        image = load_sprite("Hp_" + str(number) + ".png")
        image.set_alpha(150)
        hp_images.append(image)

    # 점수판 이미지
    score_image = load_sprite("Score.png")
    score_image.set_alpha(150)

    score_number_images = {
        "0" : load_sprite("Zero.png"),
        "1" : load_sprite("One.png"),
        "2" : load_sprite("Two.png"),
        "3" : load_sprite("Three.png"),
        "4" : load_sprite("Four.png"),
        "5" : load_sprite("Five.png"),
        "6" : load_sprite("Six.png"),
        "7" : load_sprite("Seven.png"),
        "8" : load_sprite("Eight.png"),
        "9" : load_sprite("Nine.png"),
        "?" : load_sprite("Question.png")
    }

    # 숫자 이미지 투명도
    for image in score_number_images.values() :
        image.set_alpha(150)

    ranking_character_images = {}

    # 대문자 A~Z
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" :
        ranking_character_images[letter] = load_sprite(f"{letter}.png")

    # 숫자 0~9
    ranking_character_images.update(score_number_images)

    # 숫자 0~9 (랭킹 전용으로 새로 불러오기)
    ranking_character_images.update({
        "0" : load_sprite("Zero.png"),
        "1" : load_sprite("One.png"),
        "2" : load_sprite("Two.png"),
        "3" : load_sprite("Three.png"),
        "4" : load_sprite("Four.png"),
        "5" : load_sprite("Five.png"),
        "6" : load_sprite("Six.png"),
        "7" : load_sprite("Seven.png"),
        "8" : load_sprite("Eight.png"),
        "9" : load_sprite("Nine.png")
    })

    # 문장 부호와 빈칸
    ranking_character_images.update({
        "." : load_sprite("Period.png"),
        "," : load_sprite("Comma.png"),
        "?" : load_sprite("Question.png"),
        "!" : load_sprite("Exclusion.png"),
        "_" : load_sprite("Space.png")
    })

    # 랭킹 순위 이미지
    ranking_rank_images = {
        1 : load_sprite("1st.png"),
        2 : load_sprite("2nd.png"),
        3 : load_sprite("3rd.png"),
        4 : load_sprite("4th.png"),
        5 : load_sprite("5th.png")
    }

    # 랭킹 화면 제목과 점수 안내 이미지
    ranking_title_image = load_sprite("Ranking.png")
    your_score_image = load_sprite("Your_score.png")
    new_high_score_image = load_sprite("New_high_score.png")

    # 게임 오버 이미지
    game_over_image = load_sprite("Game_over.png")

    the_pixel_shooting_image = load_sprite("The_pixel_shooting.png")
    press_x_to_start_image = load_sprite("Press_x_to_start.png")

    # 일시 정지 이미지
    pause_image = load_sprite("Pause.png")

    load_enemy_images()


# 지정한 크기로 이미지를 늘리거나 줄임
def scale_to(surface, size) :
    return p.transform.scale(surface, (size, size))


# 적과 적 탄환, 빙결, 폭발 이미지
def load_enemy_images() :
    global enemy_faces, explode_frames, indigo_explode_frames, indigo_blast_center, indigo_orbit_image
    global enemy_shot_images, purple_bomb_frames, bomb_blast_image
    global enemy_freezed, enemy_high_freezed, cryo_crystal_frames
    global star_image, big_star_frames, shine_image

    # 표정마다 기본, 눈 감기, 피격 이미지
    enemy_faces = {}
    for info in settings.ENEMY_TYPES.values() :
        for face in info["faces"] :
            enemy_faces[face] = {
                "normal" : load_sprite(face + ".png"),
                "blink" : load_sprite(face + "_blink.png"),
                "hit" : load_sprite(face + "_hit.png")
            }

    # 일반 적이 쓰러질 때의 폭발
    explode_frames = [load_sprite("Explode1.png"), load_sprite("Explode2.png")]

    # 일반 별과 큰 별 이미지
    star_image = load_sprite("Star.png")

    big_star_frames = []
    for number in range(1, 5) :
        big_star_frames.append(load_sprite("Big_star" + str(number) + ".png"))

    # 인디고가 폭발하기 직전 모습 11장과 폭발 범위에 맞게 키운 폭발 이미지
    indigo_explode_frames = []
    for number in range(1, 12) :
        indigo_explode_frames.append(load_sprite("Indigo_explode" + str(number) + ".png"))
    # 인디고 폭발 : 가운데 폭발(Explode1)과 그 주위를 도는 연기(Explode2)
    indigo_blast_center = explode_frames[0]
    indigo_orbit_image = explode_frames[1]


    # 퍼플 폭탄은 심지가 타들어 가는 14장, 폭발 이미지는 폭발 범위에 맞게 키움
    purple_bomb_frames = []
    for number in range(1, 15) :
        purple_bomb_frames.append(load_sprite("Purple_bomb" + str(number) + ".png"))
    bomb_blast_image = load_sprite("Purple_bomb_explode.png")
    # 핑크 레이저
    laser = load_sprite("Pink_lazer.png")

    # 적 종류별 탄환 이미지
    enemy_shot_images = {
        "green" : load_sprite("Green_orb.png"),
        "cyan" : load_sprite("Cyan_orb.png"),
        "purple" : purple_bomb_frames[0],
        "pink" : laser
    }

    # 적이 탄을 쏠 때 빛나는 이미지
    shine_image = load_sprite("Shine.png")

    # 빙결 이미지 (밀려서 날아가는 중에는 더 밝은 얼음)와 얼음이 깨지는 이미지
    enemy_freezed = load_sprite("Enemy_freezed.png")
    enemy_high_freezed = load_sprite("Enemy_high_freezed.png")
    cryo_crystal_frames = [load_sprite("Cryo_crystal1.png"), load_sprite("Cryo_crystal2.png")]


# pygame을 초기화한 뒤 효과음 불러오기
def load_sounds() :
    global dash_sound, boost_sound
    global bullet_sound, beam_sound, boomerang_spinning_sound, thermo_ball_sound, boomerang_sound, spark_sound, cryo_ball_sound
    global enemy_hit_sound, enemy_death_sound, enemy_shoot_sound, explode_sound
    global freezed_enemy_sound, shoot_freezed_enemy_sound, cryo_crystal_sound
    global weapon_change_sound, jet_hit_sound, low_health_sound, jet_death_sound, pause_sound, select_sound
    dash_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Dash.wav"))
    boost_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Boost.wav"))
    bullet_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Bullet.wav"))
    beam_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Beam.wav"))
    thermo_ball_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Thermo_ball.wav"))
    boomerang_spinning_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Boomerang_spinning.wav"))
    boomerang_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Boomerang.wav"))
    spark_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Spark.wav"))
    cryo_ball_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Cryo_ball.wav"))
    enemy_hit_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Enemy_hit.wav"))
    enemy_death_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Enemy_death.wav"))
    enemy_shoot_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Enemy_shoot.wav"))
    explode_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Explode.wav"))
    freezed_enemy_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Freezed_enemy.wav"))
    shoot_freezed_enemy_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Shoot_freezed_enemy.wav"))
    cryo_crystal_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Cryo_crystal.wav"))
    weapon_change_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Weapon_change.wav"))
    jet_hit_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Jet_hit.wav"))
    low_health_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Low_health.wav"))
    jet_death_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Jet_death.wav"))
    pause_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Pause.wav"))
    select_sound = p.mixer.Sound(os.path.join(SOUND_FOLDER, "Select.wav"))
