import os
import json
import pygame as p
import random as r
import settings
import assets
import player
import weapons
import enemies

p.init()

# 화면 설정
screen = p.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
p.display.set_caption("Pixel Shooting")
clock = p.time.Clock()

# 이미지는 화면을 만든 뒤 불러오기
assets.load_images()
assets.load_sounds()

# 실행하는 위치가 달라도(실행파일로 만들어도) 이 파일 옆의 BGM 폴더를 찾도록 설정
BGM_FOLDER = os.path.join(os.path.dirname(__file__), "BGM")

BGM_LIST = [
    os.path.join(BGM_FOLDER, "greengreens.wav"),
    os.path.join(BGM_FOLDER, "grassland.wav"),
    os.path.join(BGM_FOLDER, "bubblyclouds.wav"),
    os.path.join(BGM_FOLDER, "icicleisland.wav")
]
BGM_VOLUME = 0.75

current_bgm = None

def play_random_bgm() : 
    global current_bgm
    if not BGM_LIST : 
        return
    current_bgm = r.choice(BGM_LIST)
    try : 
        p.mixer.music.load(current_bgm)
        p.mixer.music.set_volume(BGM_VOLUME)
        p.mixer.music.play()
    except p.error as e : 
        print("BGM loading FAILED!")

def replay_bgm_from_loop() : 
    if current_bgm is None : 
        play_random_bgm()
        return
    try : 
        p.mixer.music.load(current_bgm)
        p.mixer.music.set_volume(BGM_VOLUME)
        p.mixer.music.play(start = 0)
    except p.error as er : 
        print(f"BGM loop play FAILED!")

p.mixer.music.set_endevent(p.USEREVENT + 1)
BGM_END_EVENT = p.USEREVENT + 1

# 랭킹 파일 경로
RANKING_FILE = os.path.join(os.path.dirname(__file__), "ranking.json")

# 최대 랭킹 인원
RANKING_LIMIT = 5


# 저장된 랭킹 불러오기
def load_ranking() :
    if not os.path.exists(RANKING_FILE) :
        return []

    try :
        with open(RANKING_FILE, "r", encoding = "utf-8") as file :
            ranking = json.load(file)

        return ranking[:RANKING_LIMIT]

    except (json.JSONDecodeError, OSError) :
        return []


# 랭킹 저장하기
def save_ranking(ranking) :
    with open(RANKING_FILE, "w", encoding = "utf-8") as file :
        json.dump(ranking, file, ensure_ascii = False, indent = 4)


# 현재 점수가 랭킹에 들어갈 위치 찾기
def get_ranking_position(score, ranking) :
    for index, record in enumerate(ranking) :
        if score > record["score"] :
            return index

    if len(ranking) < RANKING_LIMIT :
        return len(ranking)

    return None


# 현재 랭킹 불러오기
ranking_records = load_ranking()


# 배경 별 위치와 이동 속도 정하기
def decide_star_position() :
    global xlist, ylist, star_speed

    xlist = []
    ylist = []
    star_speed = []

    for i in range(settings.STAR_COUNT) :
        x = r.randint(0, settings.SCREEN_WIDTH)
        y = r.randint(0, settings.SCREEN_HEIGHT)

        xlist.append(x)
        ylist.append(y)

        # 별마다 이동 속도를 조금씩 다르게 설정
        star_speed.append(r.uniform(1, 3))


# 배경 별 표시 및 이동
def draw_star() :
    global xlist, ylist

    for i in range(settings.STAR_COUNT) :
        background_star_rect = assets.background_star_image.get_rect(
            center = (round(xlist[i]), round(ylist[i]))
        )

        screen.blit(assets.background_star_image, background_star_rect)

        # 오른쪽 아래 대각선으로 천천히 이동
        xlist[i] += star_speed[i] * 0.15
        ylist[i] += star_speed[i] * 0.3

               # 화면 오른쪽을 벗어나면 왼쪽에서 재등장
        if xlist[i] > settings.SCREEN_WIDTH + background_star_rect.width :
            xlist[i] = -background_star_rect.width
            ylist[i] = r.randint(0, settings.SCREEN_HEIGHT)

        # 화면 아래쪽을 벗어나면 위쪽에서 재등장
        if ylist[i] > settings.SCREEN_HEIGHT + background_star_rect.height :
            ylist[i] = -background_star_rect.height
            xlist[i] = r.randint(0, settings.SCREEN_WIDTH)
        

# 화면 아래쪽에 현재 체력을 반투명하게 표시
def draw_hp() :
    hp = max(0, min(player.hp, settings.JET_HP))
    hp_image = assets.hp_images[settings.JET_HP - hp]

    hp_rect = hp_image.get_rect(
        midbottom = (75, 250)
    )

    screen.blit(hp_image, hp_rect)


# 현재 무기를 화면 왼쪽 위에 표시
def draw_weapon_hud() :
    weapon_image, text_image = assets.weapon_hud_images[weapons.current_weapon]

    weapon_rect = weapon_image.get_rect(topleft = (5, 5))
    text_rect = text_image.get_rect(
        midleft = (weapon_rect.right + 5, weapon_rect.centery + 5)
    )

    screen.blit(weapon_image, weapon_rect)
    screen.blit(text_image, text_rect)


# 현재 점수를 스프라이트로 표시
def draw_score() :
    score_value = enemies.score

    # 점수판 제목 이미지
    score_rect = assets.score_image.get_rect(topleft = (40, 100))
    screen.blit(assets.score_image, score_rect)

    # 10000점 이상이면 네 자리 모두 물음표 표시
    if score_value >= 10000 :
        digits = ["?", "?", "?", "?"]

    else :
        # 실제 점수의 자릿수만큼만 표시
        digits = list(str(max(0, score_value)))

    # 숫자 이미지 배치
    number_x = score_rect.right + 10

    for digit in digits :
        number_image = assets.score_number_images[digit]
        number_rect = number_image.get_rect(
            midleft = (number_x, score_rect.centery)
        )

        screen.blit(number_image, number_rect)
        number_x = number_rect.right + 2


# 게임 오버 화면 글자
def draw_game_over() :
    # GAME OVER 이미지 출력
    title_rect = assets.game_over_image.get_rect(
        center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 - 30)
    )
    screen.blit(assets.game_over_image, title_rect)


# 시작 화면 출력
def draw_title() :
    # 게임 제목
    title_rect = assets.the_pixel_shooting_image.get_rect(
        center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 - 50)
    )
    screen.blit(assets.the_pixel_shooting_image, title_rect)

    # 시작 안내 문구
    if title_starting or (settings.game_time // 250) % 2 == 0 :
        guide_rect = assets.press_x_to_start_image.get_rect(
            center = (settings.SCREEN_WIDTH // 2, settings.SCREEN_HEIGHT // 2 + 80)
        )
        screen.blit(assets.press_x_to_start_image, guide_rect)


# 숫자 점수를 6자리 스프라이트로 표시
def draw_ranking_number(score, x, y) :
    digits = list(f"{score:06d}")

    for digit in digits :
        image = assets.ranking_character_images[digit]
        rect = image.get_rect(topleft = (x, y))
        screen.blit(image, rect)
        x = rect.right + 2


# 랭킹 화면 출력
def draw_ranking() :
    title_rect = assets.ranking_title_image.get_rect(
        midtop = (settings.SCREEN_WIDTH // 2, 30)
    )
    screen.blit(assets.ranking_title_image, title_rect)

    for rank in range(5) :
        y = 120 + rank * 55

        # 순위 이미지
        rank_image = assets.ranking_rank_images[rank + 1]
        rank_rect = rank_image.get_rect(topleft = (150, y))
        screen.blit(rank_image, rank_rect)

        # 이니셜 입력 중인 경우
        if game_state == "ranking_entry" and rank == ranking_position :
            name = "".join(ranking_input)
            score = enemies.score

        # 저장된 랭킹 표시
        elif rank < len(ranking_records) :
            record = ranking_records[rank]
            name = record["name"]
            score = record["score"]

        else :
            name = "___"
            score = 0

        # 이름 표시
        name_x = 250

        for character_index, character in enumerate(name) :
            image = assets.ranking_character_images[character]
            rect = image.get_rect(topleft = (name_x, y))

            # 현재 선택된 글자 깜빡이기
            if game_state == "ranking_entry" and rank == ranking_position :
                if character_index == ranking_cursor :
                    if (settings.game_time // 50) % 2 == 0 :
                        screen.blit(image, rect)
                else :
                    screen.blit(image, rect)
            else :
                screen.blit(image, rect)

            name_x = rect.right + 3

        # 점수 표시
        draw_ranking_number(score, 550, y)

    # 현재 점수 안내
    if ranking_position is None :
        image = assets.your_score_image
        image_rect = image.get_rect(midleft = (150, 410))
        screen.blit(image, image_rect)

        # 랭킹 점수 열 바로 아래에 현재 점수 표시
        draw_ranking_number(enemies.score, 550, 395)

    else :
        image = assets.new_high_score_image
        image_rect = image.get_rect(
            center = (settings.SCREEN_WIDTH // 2, 410)
        )
        screen.blit(image, image_rect)


# 이니셜 입력 및 랭킹 저장
def register_ranking() :
    global ranking_records
    global game_state, ranking_display_time

    name = "".join(ranking_input)

    new_record = {
        "name" : name,
        "score" : enemies.score
    }

    ranking_records[ranking_position] = new_record

    save_ranking(ranking_records)

    game_state = "ranking_display"
    ranking_display_time = settings.game_time


# 게임 상태 : "playing" 플레이 중, "exploding" 제트 폭발 중, "game_over" 게임 오버 화면
game_state = "title"
title_starting = False
title_start_time = 0
game_over_time = 0
paused = False
ranking_position = None
ranking_input = ["_", "_", "_"]
ranking_cursor = 0
ranking_display_time = 0
low_health_sound_played = False
jet_explode_center = (0, 0)

# 제트 폭발 전용 큰 별
jet_death_stars = []
JET_STAR_INITIAL_SPEED = 30.0
JET_STAR_DECELERATION = 0.8
JET_STAR_LIFETIME = 50


# 폭발이 끝난 뒤 랭킹 진입 여부 확인
def start_ranking() :
    global game_state, ranking_position
    global ranking_input, ranking_cursor, ranking_display_time

    ranking_position = get_ranking_position(enemies.score, ranking_records)

    ranking_input = ["_", "_", "_"]
    ranking_cursor = 0
    ranking_display_time = 0

    if ranking_position is not None :
        ranking_records.insert(ranking_position, {
            "name" : "___",
            "score" : enemies.score
        })

        ranking_records[:] = ranking_records[:RANKING_LIMIT]

        game_state = "ranking_entry"

    else :
        game_state = "ranking_display"
        ranking_display_time = settings.game_time


# 게임 오버 : 화면의 적과 탄환을 모두 지우고 제트 폭발
def start_game_over() :
    global game_state, game_over_time, jet_explode_center, jet_death_stars

    jet_explode_center = player.get_jet_rect(player.get_jet_image()).center
    enemies.clear_all()
    weapons.reset()
    p.mixer.stop()
    p.mixer.music.stop()
    assets.jet_death_sound.play()

    # 8방향으로 큰 별 생성
    jet_death_stars = []

    for angle in range(0, 360, 45) :
        direction = p.math.Vector2(1, 0).rotate(angle)

        jet_death_stars.append({
            "position" : p.math.Vector2(jet_explode_center),
            "velocity" : direction * JET_STAR_INITIAL_SPEED,
            "age" : 0
        })

    game_state = "exploding"
    game_over_time = settings.game_time


# 다시 시작 : 제트, 무기, 적 상태를 처음으로 되돌림
def restart() :
    global game_state, low_health_sound_played, paused
    global title_starting, title_start_time

    title_starting = False
    title_start_time = 0

    settings.game_time = 0
    paused = False

    player.reset()
    weapons.reset()
    enemies.reset()
    enemies.score = 0
    low_health_sound_played = False
    play_random_bgm()
    game_state = "playing"

star_guarder = 0

running = True

while running :
    # 일시정지 상태가 아닐 때만 게임 시간 증가
    for event in p.event.get() :
        if event.type == p.QUIT :
            running = False

        if event.type == BGM_END_EVENT :
            if game_state == "playing" and not paused :
                replay_bgm_from_loop()

        if event.type == p.KEYDOWN :
            if game_state == "title" :
                if event.key == p.K_x and not title_starting :
                    title_starting = True
                    title_start_time = settings.game_time
                    assets.select_sound.play()

            if game_state == "playing" :
                if event.key == p.K_p :
                    paused = not paused

                    if paused :
                        p.mixer.pause()
                        p.mixer.music.pause()
                        assets.pause_sound.play()
                    else :
                        p.mixer.unpause()
                        p.mixer.music.unpause()
                        assets.select_sound.play()

                elif not paused and (event.key == p.K_a or event.key == p.K_s) :
                    weapons.change_weapon(event.key)

            elif game_state == "game_over" :
                if event.key in (p.K_RETURN, p.K_KP_ENTER, p.K_SPACE) :
                    restart()

            elif game_state == "ranking_entry" :
                if event.key == p.K_i :
                    characters = list(assets.ranking_character_images.keys())

                    # 물음표를 쉼표와 느낌표 사이로 이동
                    characters.remove("?")
                    characters.insert(characters.index("!") , "?")

                    current = characters.index(ranking_input[ranking_cursor])
                    ranking_input[ranking_cursor] = characters[(current + 1) % len(characters)]

                    assets.weapon_change_sound.play()

                elif event.key == p.K_k :
                    characters = list(assets.ranking_character_images.keys())

                    # 물음표를 쉼표와 느낌표 사이로 이동
                    characters.remove("?")
                    characters.insert(characters.index("!") , "?")

                    current = characters.index(ranking_input[ranking_cursor])
                    ranking_input[ranking_cursor] = characters[(current - 1) % len(characters)]

                    assets.weapon_change_sound.play()

                elif event.key == p.K_j :
                    if ranking_cursor > 0 :
                        ranking_cursor -= 1
                        assets.select_sound.play()

                elif event.key == p.K_l :
                    if ranking_cursor == 2 :
                        assets.select_sound.play()
                        register_ranking()
                    else :
                        ranking_cursor += 1
                        assets.select_sound.play()

    screen.fill(("#000050"))

    if star_guarder == 0 : 
        decide_star_position()
        star_guarder = 1

    if not (game_state == "playing" and paused) :
        draw_star()
    else :
        # 별의 위치는 바꾸지 않고 현재 위치에 그대로 표시
        for i in range(settings.STAR_COUNT) :
            background_star_rect = assets.background_star_image.get_rect(
                center = (round(xlist[i]), round(ylist[i]))
            )
            screen.blit(assets.background_star_image, background_star_rect)
    
    if game_state == "playing" and not paused :
        keys = p.key.get_pressed()

        player.move_and_dash(keys)
        player.update_dash_trails()
        player.boost(keys)
        weapons.update_bullets()
        weapons.update_beams()
        weapons.update_thermo_balls()
        weapons.update_boomerangs()
        weapons.update_sparks()
        weapons.update_cryo_balls()
        weapons.weapon(keys)
        enemies.update_enemies()
        enemies.update_enemy_shots()
        enemies.check_hits()
        enemies.check_jet_hits()

        # 체력이 처음 1이 되었을 때만 효과음 재생
        if player.hp == 1 and not low_health_sound_played :
            assets.low_health_sound.play()
            low_health_sound_played = True

        # 체력이 0이 되거나 적이 화면 바닥에 닿으면 게임 오버
        if enemies.enemy_reached_bottom() :
            player.hp = 0

        if player.hp <= 0 :
            start_game_over()

    if game_state == "title" :
        draw_title()

    elif game_state == "playing" :
        # 적과 폭발 효과는 제트와 무기보다 먼저 그림
        enemies.draw(screen)

        # 대시 잔상 먼저 그리기
        player.draw_dash_trails(screen)

        # 무적 동안은 깜빡이며 그림
        if player.is_visible() :
            jet_sprite = player.get_jet_image()
            screen.blit(jet_sprite, player.get_jet_rect(jet_sprite))

        for bullet_rect in weapons.bullets :
            screen.blit(assets.bullet, bullet_rect)

        for beam in weapons.beams :
            screen.blit(beam["image"], beam["rect"])

        for ball in weapons.thermo_balls :
            screen.blit(ball["image"], ball["rect"])

        for boomerang in weapons.boomerangs :
            screen.blit(boomerang["image"], boomerang["rect"])

        for spark in weapons.sparks :
            screen.blit(spark["image"], spark["rect"])

        for ball2 in weapons.cryo_balls :
            screen.blit(ball2["image"], ball2["rect"])

    elif game_state == "exploding" :
        elapsed = settings.game_time - game_over_time

        # 폭발 이미지 3개가 공전
        angle = settings.INDIGO_ORBIT_SPEED * elapsed / 1000

        # 가운데 폭발 이미지 : 작은 반경으로 공전
        center_offset = p.math.Vector2(
            settings.INDIGO_CENTER_ORBIT_RADIUS, 0
        ).rotate(angle)

        center_position = (
            jet_explode_center[0] + center_offset.x,
            jet_explode_center[1] + center_offset.y
        )

        screen.blit(
            assets.indigo_blast_center,
            assets.indigo_blast_center.get_rect(
                center = (round(center_position[0]), round(center_position[1]))
            )
        )

        # 양쪽 폭발 이미지 : 큰 반경으로 서로 반대편에서 공전
        for offset_angle in (0, 180) :
            offset = p.math.Vector2(
                settings.INDIGO_ORBIT_RADIUS, 0
            ).rotate(angle + offset_angle)

            position = (
                jet_explode_center[0] + offset.x,
                jet_explode_center[1] + offset.y
            )

            screen.blit(
                assets.indigo_orbit_image,
                assets.indigo_orbit_image.get_rect(
                    center = (round(position[0]), round(position[1]))
                )
            )

        
        # 제트 전용 큰 별 8개
        for star in jet_death_stars :
            star_frame = (star["age"] // 4) % len(assets.big_star_frames)
            star_image = assets.big_star_frames[star_frame]

            screen.blit(
                star_image,
                star_image.get_rect(
                    center = (
                        round(star["position"].x),
                        round(star["position"].y)
                    )
                )
            )

            star["position"] += star["velocity"]
            star["velocity"] *= JET_STAR_DECELERATION
            star["age"] += 1

        # 수명이 끝난 별 제거
        jet_death_stars = [
            star for star in jet_death_stars
            if star["age"] < JET_STAR_LIFETIME
        ]

        if elapsed >= settings.GAME_OVER_DELAY :
            start_ranking()

    elif game_state in ("ranking_entry", "ranking_display") :
        draw_ranking()

    elif game_state == "game_over" :
        draw_game_over()

    # 타이틀 화면에서 1.5초 대기 후 게임 시작
    if game_state == "title" and title_starting :
        if settings.game_time - title_start_time >= 1500 :
            restart()

    # 랭킹 화면 표시 시간 확인
    if game_state == "ranking_display" :
        elapsed = settings.game_time - ranking_display_time

        # 순위권 진입 시 5초, 진입 실패 시 10초
        display_duration = 5000 if ranking_position is not None else 10000

        if elapsed >= display_duration :
            game_state = "game_over"
            game_over_time = settings.game_time

    # 게임 오버 화면을 3초 동안 표시한 뒤 시작 화면으로 이동
    if game_state == "game_over" :
        if settings.game_time - game_over_time >= 3000 :
            game_state = "title"
            title_starting = False
            title_start_time = 0

    # 랭킹과 게임 오버 화면에서는 체력바 숨기기
    if game_state not in ("title", "ranking_entry", "ranking_display", "game_over") :
        draw_hp()

    # 플레이 중에는 무기와 점수 표시
    if game_state == "playing" :
        draw_weapon_hud()
        draw_score()

    # 일시정지 표시
    if paused :
        if (p.time.get_ticks() // 250) % 2 == 0 :
            pause_rect = assets.pause_image.get_rect(
                bottomleft = (50, settings.SCREEN_HEIGHT - 50)
            )
            screen.blit(assets.pause_image, pause_rect)

    p.display.flip()
    elapsed_time = clock.tick(settings.FPS)

    if not paused :
        settings.game_time += elapsed_time

p.quit()
