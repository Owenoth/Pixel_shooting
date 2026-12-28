import random as r
import pygame as p
import settings
import assets
import player
import weapons

# 화면에 있는 적 목록
# 적의 상태(state) : "alive" 살아 있음, "frozen" 얼어 있음, "dying" 인디고 폭발 직전, "dead" 제거 대기
enemies = []

# 적이 발사한 탄환 목록 (구체, 폭탄, 레이저)
enemy_shots = []

# 폭발, 얼음 깨짐 같은 효과 목록
effects = []

# 적 사망 시 별 효과 목록
death_effects = []
score = 0

# 별 효과 설정
DEATH_IMAGE_DURATION = 100
STAR_INITIAL_SPEED = 25.0
STAR_DECELERATION = 0.7
STAR_LIFETIME = 15
STAR_WAVE_DELAY = 300
STAR_SEQUENTIAL_DELAY = 100
BIG_STAR_FRAME_INTERVAL = 100
ENEMY_SHOOT_FLASH_DURATION = 50

# 첫 적은 게임 시작 직후 바로 등장
next_spawn_time = 0

SCREEN_RECT = p.Rect(0, 0, settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)


# 다음 눈 깜빡임까지의 시간을 무작위로 정함
def next_blink_time(now) :
    return now + r.randint(settings.ENEMY_BLINK_MIN_INTERVAL, settings.ENEMY_BLINK_MAX_INTERVAL)


# 현재 체력에 맞는 표정 이미지 묶음
def current_face(enemy) :
    faces = settings.ENEMY_TYPES[enemy["kind"]]["faces"]
    return assets.enemy_faces[faces[max(enemy["hp"], 1) - 1]]


# 화면 위쪽 바깥의 무작위 위치에 적 하나를 만듦
def spawn_enemy(now, kind = None) :
    if kind is None :
        kind = r.choice(list(settings.ENEMY_TYPES))
    info = settings.ENEMY_TYPES[kind]

    enemy = {
        "kind" : kind,
        "state" : "alive",
        "hp" : len(info["faces"]),
        "speed" : info["speed"],
        "hit_time" : -settings.ENEMY_HIT_DURATION,
        "shoot_flash_time" : -ENEMY_SHOOT_FLASH_DURATION,
        "pending_damage" : False,
        "blink_start" : next_blink_time(now),
        "next_shot_time" : None,
        "burst_left" : 0,
        "has_shot" : False,
        "frozen_time" : 0,
        "pushed" : False,
        "push_x" : 0,
        "push_y" : 0,
        "dying_time" : 0
    }
    enemy["image"] = current_face(enemy)["normal"]
    rect = enemy["image"].get_rect()

    # 그림의 실제 모양 크기만큼 여백을 두어 화면 가장자리에서 잘리지 않게 함
    parts = assets.get_mask(enemy["image"]).get_bounding_rects()
    margin = parts[0].unionall(parts[1:]).width // 2 + 5
    enemy["x"] = r.randint(margin, settings.SCREEN_WIDTH - margin)
    enemy["y"] = -rect.height / 2
    rect.center = (enemy["x"], round(enemy["y"]))
    enemy["rect"] = rect

    enemies.append(enemy)
    return enemy


# 점수에 따라 적이 만들어지는 간격을 정함
def get_spawn_interval() :
    interval_range = settings.ENEMY_SPAWN_INTERVAL[0][1] # 기본값 : 첫 구간 (0점일 때)

    for min_score, range_ in settings.ENEMY_SPAWN_INTERVAL :
        if score > min_score :
            interval_range = range_

    return r.randint(*interval_range)


# ---------------------------------------------------------------- 효과


# 정해진 이미지들을 순서대로 한 번 보여주는 효과
def add_effect(frames, center, now, interval) :
    effects.append({"frames" : frames, "center" : center, "start_time" : now, "interval" : interval})


# 인디고와 퍼플이 공유하는 회전 폭발 효과
def add_orbit_blast_effect(center, now, duration, center_image, radius, blast_type) :
    add_effect([center_image], center, now, duration)

    effects[-1]["orbit"] = True
    effects[-1]["center_image"] = center_image
    effects[-1]["orbit_image"] = assets.indigo_orbit_image
    effects[-1]["radius"] = radius
    effects[-1]["blast_type"] = blast_type

    add_blast_star_effect(center, now)


# 가운데 폭발과 바깥 연기 두 개가 각각 공전
def draw_orbit(screen, effect, now) :
    elapsed = now - effect["start_time"]
    angle = settings.INDIGO_ORBIT_SPEED * elapsed / 1000

    # 가운데 폭발 이미지
    center_image = effect["center_image"]
    center_offset = p.math.Vector2(
        settings.INDIGO_CENTER_ORBIT_RADIUS, 0
    ).rotate(angle)

    center_position = (
        effect["center"][0] + center_offset.x,
        effect["center"][1] + center_offset.y
    )

    screen.blit(
        center_image,
        center_image.get_rect(
            center = (round(center_position[0]), round(center_position[1]))
        )
    )

    # 연기 두 개는 큰 반경으로 서로 반대편에서 공전
    orbit_image = effect["orbit_image"]

    for offset_angle in (0, 180) :
        offset = p.math.Vector2(
            settings.INDIGO_ORBIT_RADIUS, 0
        ).rotate(angle + offset_angle)

        position = (
            effect["center"][0] + offset.x,
            effect["center"][1] + offset.y
        )

        screen.blit(
            orbit_image,
            orbit_image.get_rect(
                center = (round(position[0]), round(position[1]))
            )
        )


# 별 하나를 생성
def add_star_particle(effect, angle, delay = 0, curve = 0) :
    effect["stars"].append({
        "x" : effect["center"][0],
        "y" : effect["center"][1],
        "angle" : angle,
        "speed" : STAR_INITIAL_SPEED,
        "delay" : delay,
        "age" : 0,
        "curve" : curve,
        "launched" : False
    })


# 무작위 별 패턴 생성 (적 사망 및 폭발 공용)
def add_random_star_pattern(effect, delay) :
    pattern = effect["pattern"]
    effect["star_delay"] = delay

    if pattern == 1 :
        for angle in (-135, -45, 45, 135) :
            add_star_particle(effect, angle, delay)

        for angle in (-90, 0, 90, 180) :
            add_star_particle(effect, angle, delay + STAR_WAVE_DELAY)

    elif pattern == 2 :
        for i, angle in enumerate((-90, -45, 0, 45, 90, 135, 180, 225)) :
            add_star_particle(effect, angle, delay + i * STAR_SEQUENTIAL_DELAY)

    elif pattern == 3 :
        effect["big_star"] = True

        for frame_index, angle in ((0, -45), (2, 45), (4, 135), (6, 225)) :
            add_star_particle(effect, angle, delay + frame_index * BIG_STAR_FRAME_INTERVAL)

    elif pattern == 4 :
        for angle in (-90, -135, -45) :
            add_star_particle(effect, angle, delay)

    elif pattern == 5 :
        for angle, curve in (
            (-90, 15),
            (0, 15),
            (90, 15),
            (180, 15)
        ) :
            add_star_particle(effect, angle, delay, curve)


# 적 사망 시 무작위 별 효과 생성
def add_death_effect(enemy, now, show_image = True) :
    global score
    center = enemy["rect"].center

    effect = {
        "center" : center,
        "image" : current_face(enemy)["hit"].copy() if show_image else None,
        "start_time" : now,
        "stars" : [],
        "pattern" : r.randint(1, 5),
        "big_star" : False
    }

    add_random_star_pattern(effect, DEATH_IMAGE_DURATION)

    death_effects.append(effect)


# 인디고와 퍼플 폭발이 끝나면 무작위 별 효과 생성
def add_blast_star_effect(center, now) :
    effect = {
        "center" : center,
        "image" : None,
        "start_time" : now,
        "stars" : [],
        "pattern" : r.randint(1, 5),
        "big_star" : False
    }

    add_random_star_pattern(effect, 0)

    death_effects.append(effect)


# 별 효과 갱신
def update_death_effects(now) :
    for effect in death_effects :
        elapsed = now - effect["start_time"]

        for star in effect["stars"] :
            if elapsed < star["delay"] :
                continue

            if not star["launched"] :
                star["launched"] = True

            if star["age"] >= STAR_LIFETIME :
                continue

            star["angle"] += star["curve"]

            import math
            angle = math.radians(star["angle"])

            star["x"] += math.cos(angle) * star["speed"]
            star["y"] += math.sin(angle) * star["speed"]

            star["speed"] *= STAR_DECELERATION
            star["age"] += 1

    death_effects[:] = [
        effect for effect in death_effects
        if any(star["age"] < STAR_LIFETIME for star in effect["stars"])
        or now - effect["start_time"] < DEATH_IMAGE_DURATION
    ]


# 별 효과 그리기
def draw_death_effects(screen, now) :
    for effect in death_effects :
        elapsed = now - effect["start_time"]

        # 일반 적은 사망 이미지를 보여 주고, 얼음은 바로 별 효과로 넘어감
        if elapsed < DEATH_IMAGE_DURATION and effect["image"] is not None :
            image = effect["image"]
            screen.blit(image, image.get_rect(center = effect["center"]))
            continue

        # 일반 별을 먼저 그려 큰 별보다 아래에 배치
        for star in effect["stars"] :
            if elapsed < star["delay"] :
                # 두 번째 패턴은 별들이 중앙에 모여 있는 모습으로 시작
                if effect["pattern"] == 2 :
                    screen.blit(
                        assets.star_image,
                        assets.star_image.get_rect(center = effect["center"])
                    )
                continue

            if star["age"] >= STAR_LIFETIME :
                continue

            image = assets.star_image
            rect = image.get_rect(center = (round(star["x"]), round(star["y"])))
            screen.blit(image, rect)

        # 큰 별은 일반 별보다 위에 표시
        if effect["big_star"] :
            big_elapsed = elapsed - effect["star_delay"]
            frame_index = min(
                big_elapsed // BIG_STAR_FRAME_INTERVAL,
                7
            )
            frame_index = int(frame_index) % len(assets.big_star_frames)

            image = assets.big_star_frames[frame_index]
            screen.blit(image, image.get_rect(center = effect["center"]))


# 폭발 중심에서 반경 안에 있는 플레이어 탄환을 모두 없앰
def blow_away_player_shots(center, radius) :
    center = p.math.Vector2(center)

    def is_far(rect) :
        return center.distance_to(rect.center) > radius

    weapons.bullets[:] = [rect for rect in weapons.bullets if is_far(rect)]
    for shots in (weapons.beams, weapons.thermo_balls, weapons.boomerangs, weapons.sparks, weapons.cryo_balls) :
        shots[:] = [shot for shot in shots if is_far(shot["rect"])]


# 인디고 폭발에 닿은 그린·시안 탄환 제거
def blow_away_enemy_shots(center, radius, now) :
    center = p.math.Vector2(center)

    for shot in enemy_shots :
        if shot["dead"] :
            continue

        if center.distance_to(shot["rect"].center) > radius :
            continue

        # 그린과 시안의 탄환은 제거
        if shot["kind"] in ("green", "cyan") :
            destroy_enemy_shot(shot, now)

        # 퍼플 폭탄은 폭발 준비 시작
        elif shot["attack"] == "bomb" :
            start_bomb_explosion(shot, now, give_score = True)


# ---------------------------------------------------------------- 피해, 빙결, 죽음


# 적마다 다르게 점수 올리기
def add_score(enemy) : 
    global score

    score += settings.ENEMY_TYPES[enemy["kind"]]["score"]


# 적의 공격기마다 다르게 점수 올리기
def add_shot_score(shot) : 
    global score

    score += settings.ENEMY_SHOT_SCORE[shot["attack"]]


# 적을 쓰러뜨림 (인디고는 바로 사라지지 않고 폭발을 준비)
def kill_enemy(enemy, now) :
    if enemy["state"] in ("dead", "dying") :
        return

    if enemy["state"] == "frozen" :
        shatter_enemy(enemy, now)
        return

    if enemy["kind"] == "indigo" :
        enemy["state"] = "dying"
        enemy["dying_time"] = now
        assets.enemy_hit_sound.play()
        return

    enemy["state"] = "dead"
    assets.enemy_death_sound.play()
    add_score(enemy)
    add_death_effect(enemy, now)


# 모든 무기는 체력을 1씩 깎음
def damage_enemy(enemy, now) :
    # 오렌지와 옐로우는 피격 모션이 끝난 뒤 체력 감소
    if enemy["kind"] in ("orange", "yellow") :
        if enemy["pending_damage"] :
            return

        # 마지막 체력이라면 즉시 사망
        if enemy["hp"] <= 1 :
            enemy["hp"] = 0
            kill_enemy(enemy, now)
            return

        enemy["pending_damage"] = True
        enemy["hit_time"] = now
        assets.enemy_hit_sound.play()
        return

    enemy["hp"] -= 1
    enemy["hit_time"] = now

    if enemy["hp"] <= 0 :
        kill_enemy(enemy, now)
    else :
        assets.enemy_hit_sound.play()


# 크라이오 볼에 맞은 적은 그 자리에 멈춰서 얼어붙음
def freeze_enemy(enemy, now) :
    enemy["state"] = "frozen"
    enemy["frozen_time"] = now
    enemy["image"] = current_face(enemy)["normal"]
    add_score(enemy)
    assets.freezed_enemy_sound.play()


# 얼어 있던 적이 깨지면서 죽음 (인디고는 깨지면서 폭발도 함)
def shatter_enemy(enemy, now) :
    global score

    if enemy["state"] == "dead" :
        return

    enemy["state"] = "dead"
    assets.enemy_death_sound.play()
    score += 5
    add_death_effect(enemy, now, show_image = False)

    if enemy["kind"] == "indigo" :
        indigo_blast(enemy["rect"].center, now)


# 인디고 폭발 : 주변의 플레이어 탄환과 적을 모두 날려 버림
def indigo_blast(center, now) :
    assets.explode_sound.play()

    add_orbit_blast_effect(
        center,
        now,
        settings.INDIGO_BLAST_DURATION,
        assets.indigo_blast_center,
        settings.INDIGO_BLAST_RADIUS,
        "indigo"
    )

    blow_away_enemy_shots(center, settings.INDIGO_BLAST_RADIUS, now)

    center_vector = p.math.Vector2(center)
    for other in enemies :
        if other["state"] in ("alive", "frozen") :
            if center_vector.distance_to(other["rect"].center) <= settings.INDIGO_BLAST_RADIUS :
                kill_enemy(other, now)


# 퍼플 폭탄의 폭발 준비 시작
def start_bomb_explosion(bomb, now, give_score = False) :
    if bomb["dead"] or bomb["exploding"] :
        return

    if give_score :
        add_shot_score(bomb)

    bomb["exploding"] = True
    bomb["explode_time"] = now
    bomb["image"] = assets.purple_bomb_frames[0]


# 퍼플 폭탄 폭발 : 주변의 플레이어 탄환만 날려 버림
def explode_bomb(bomb, now) :
    if bomb["dead"] :
        return

    bomb["dead"] = True
    assets.explode_sound.play()

    add_orbit_blast_effect(
        bomb["rect"].center,
        now,
        settings.BOMB_EXPLODE_DURATION,
        assets.bomb_blast_image,
        settings.BOMB_BLAST_RADIUS,
        "purple"
    )

    blow_away_player_shots(
        bomb["rect"].center,
        settings.BOMB_BLAST_RADIUS
    )


# 폭발 효과가 지속되는 동안 범위 안의 대상에게 판정 적용
def update_blast_hits(now) :
    for effect in list(effects) :
        if not effect.get("orbit") :
            continue

        if now - effect["start_time"] >= effect["interval"] :
            continue

        center = p.math.Vector2(effect["center"])
        radius = effect["radius"]

        # 플레이어 탄환 제거
        blow_away_player_shots(effect["center"], radius)

        # 인디고 폭발은 그린과 시안의 탄환도 제거
        if effect["blast_type"] == "indigo" :
            blow_away_enemy_shots(effect["center"], radius, now)

        # 인디고만 주변 적을 제거
        if effect["blast_type"] == "indigo" :
            for enemy in enemies :
                if enemy["state"] in ("alive", "frozen") :
                    if center.distance_to(enemy["rect"].center) <= radius :
                        kill_enemy(enemy, now)


# ---------------------------------------------------------------- 적 공격


# 적 아래쪽에서 종류에 맞는 탄환을 발사
def fire_enemy_shot(enemy, now) :
    attack = settings.ENEMY_TYPES[enemy["kind"]]["attack"]
    image = assets.enemy_shot_images[enemy["kind"]]
    rect = image.get_rect()

    if attack == "laser" :
        # 레이저는 적의 몸 가운데에서 아래로 뻗어 나감
        rect.midtop = enemy["rect"].center
    else :
        rect.center = (enemy["rect"].centerx, enemy["rect"].centery + 20)

    enemy_shots.append({
    "kind" : enemy["kind"],
    "attack" : attack,
    "image" : assets.purple_bomb_frames[0] if attack == "bomb" else image,
    "rect" : rect,
    "x" : rect.centerx,
    "y" : rect.centery,
    "start_y" : rect.centery,
    "speed" : settings.ENEMY_SHOT_SPEED[attack],
    "dead" : False,
    "exploding" : False,
    "explode_time" : 0
    })

    enemy["shoot_flash_time"] = now
    assets.enemy_shoot_sound.play()


# 공격하는 적은 한 번의 공격만 실행 (시안은 2연사)
def update_enemy_attack(enemy, now) :
    info = settings.ENEMY_TYPES[enemy["kind"]]

    if info["attack"] is None or enemy["rect"].top < 0 :
        return

    if enemy["has_shot"] :
        return

    if enemy["next_shot_time"] is None :
        enemy["next_shot_time"] = now + r.randint(*settings.ENEMY_FIRST_SHOT_DELAY)
        return

    if now < enemy["next_shot_time"] :
        return

    if enemy["burst_left"] == 0 :
        enemy["burst_left"] = info["shots"]

    fire_enemy_shot(enemy, now)
    enemy["burst_left"] -= 1

    if enemy["burst_left"] > 0 :
        enemy["next_shot_time"] = now + settings.ENEMY_BURST_INTERVAL
    else :
        enemy["has_shot"] = True


# 적 탄환 이동 (퍼플 폭탄은 폭발 준비 애니메이션 후 폭발)
def update_enemy_shots() :
    now = settings.game_time

    for shot in enemy_shots :
        if shot["attack"] == "bomb" :

            if shot["exploding"] :
                elapsed = now - shot["explode_time"]
                duration = settings.INDIGO_EXPLODE_FRAME_INTERVAL * len(assets.purple_bomb_frames)

                if elapsed >= duration :
                    explode_bomb(shot, now)
                else :
                    frame_index = elapsed // settings.INDIGO_EXPLODE_FRAME_INTERVAL
                    frame_index = min(frame_index, len(assets.purple_bomb_frames) - 1)
                    shot["image"] = assets.purple_bomb_frames[frame_index]

            else :
                shot["y"] += shot["speed"]

                if shot["y"] >= settings.BOMB_GROUND_Y :
                    start_bomb_explosion(shot, now)

        else :
            shot["y"] += shot["speed"]

        shot["rect"] = shot["image"].get_rect(
            center = (round(shot["x"]), round(shot["y"]))
        )

    enemy_shots[:] = [
        shot for shot in enemy_shots
        if not shot["dead"] and shot["rect"].top < settings.SCREEN_HEIGHT
    ]


# ---------------------------------------------------------------- 적 이동


# 일정 간격으로 적을 등장시키고, 상태에 따라 이동과 이미지를 갱신
def update_enemies() :
    global next_spawn_time

    now = settings.game_time

    if now >= next_spawn_time : 
        spawn_enemy(now)
        next_spawn_time = now + get_spawn_interval()

    indigo_time = settings.INDIGO_EXPLODE_FRAME_INTERVAL * len(assets.indigo_explode_frames)

    for enemy in enemies :
        if enemy["state"] == "alive" :
            face = current_face(enemy)

            # 오렌지와 옐로우의 피격 대기 상태
            if enemy["pending_damage"] :
                enemy["image"] = face["hit"]

                if now - enemy["hit_time"] >= settings.ENEMY_HIT_DURATION :
                    enemy["pending_damage"] = False
                    enemy["hp"] -= 1

                    if enemy["hp"] <= 0 :
                        kill_enemy(enemy, now)
                        continue

                    enemy["image"] = current_face(enemy)["normal"]
                    enemy["y"] += enemy["speed"]

            else :
                enemy["y"] += enemy["speed"]

                # 일반 피격 및 눈 깜빡임
                if now - enemy["hit_time"] < settings.ENEMY_HIT_DURATION :
                    enemy["image"] = face["hit"]
                elif now >= enemy["blink_start"] :
                    enemy["image"] = face["blink"]
                    if now - enemy["blink_start"] >= settings.ENEMY_BLINK_DURATION :
                        enemy["blink_start"] = next_blink_time(now)
                else :
                    enemy["image"] = face["normal"]

                update_enemy_attack(enemy, now)

                # 탄환을 발사하면 잠깐 Shine 이미지로 변경
                if now - enemy["shoot_flash_time"] < ENEMY_SHOOT_FLASH_DURATION :
                    enemy["image"] = assets.shine_image

        elif enemy["state"] == "frozen" :
            # 얼어 있는 동안은 가만히 있고, 제트가 밀면 그 방향으로 날아감
            if enemy["pushed"] :
                enemy["x"] += enemy["push_x"]
                enemy["y"] += enemy["push_y"]
            if now - enemy["frozen_time"] >= settings.FREEZE_DURATION :
                shatter_enemy(enemy, now)

        elif enemy["state"] == "dying" :
            # 인디고는 그 자리에서 부풀어 오르다가 폭발
            elapsed = now - enemy["dying_time"]
            if elapsed >= indigo_time :
                enemy["state"] = "dead"
                add_score(enemy)
                indigo_blast(enemy["rect"].center, now)
            else :
                frame_index = elapsed // settings.INDIGO_EXPLODE_FRAME_INTERVAL
                enemy["image"] = assets.indigo_explode_frames[frame_index]

        enemy["rect"].center = (round(enemy["x"]), round(enemy["y"]))

    push_frozen_enemies(now)

    # 쓰러진 적, 화면 아래로 내려간 적, 밀려서 화면 밖으로 나간 얼음은 제거
    enemies[:] = [
        enemy for enemy in enemies
        if enemy["state"] != "dead"
        and enemy["rect"].top < settings.SCREEN_HEIGHT
        and (not enemy["pushed"] or SCREEN_RECT.colliderect(enemy["rect"]))
    ]

    # 이미지가 모두 지나간 효과는 제거
    effects[:] = [
        effect for effect in effects
        if now - effect["start_time"] < effect["interval"] * len(effect["frames"])
    ]

    update_blast_hits(now)
    update_death_effects(now)


# 충돌 판정에 쓰는 적의 모양 (얼어 있으면 얼음 모양)
def body_image(enemy) :
    if enemy["state"] == "frozen" :
        return assets.enemy_freezed
    return enemy["image"]


# 제트로 얼어 있는 적을 밀면 제트 반대 방향으로 날아가고, 날아가는 얼음에 닿은 적은 같이 죽음
# (단, 오렌지와 옐로우는 체력이 1 깎임)
def push_frozen_enemies(now) :
    global score

    jet_image = player.get_jet_image()
    jet_image, jet_rect = player.get_jet_hitbox(jet_image)

    for enemy in enemies :
        if enemy["state"] != "frozen" :
            continue

        if not enemy["pushed"] :
            if is_touching(body_image(enemy), enemy["rect"], jet_image, jet_rect) :
                # 어느 방향에서 닿아도 무조건 위쪽으로 날아감
                enemy["pushed"] = True
                enemy["push_x"] = 0
                enemy["push_y"] = -settings.FROZEN_PUSH_SPEED
                enemy.setdefault("ice_hit", set())
                score += 10
                assets.shoot_freezed_enemy_sound.play()
            continue

        already_hit = enemy.setdefault("ice_hit", set())

        for other in enemies :
            if other is enemy or other["state"] != "alive" :
                continue

            if id(other) in already_hit :
                continue

            if is_touching(body_image(other), other["rect"], body_image(enemy), enemy["rect"]) :
                already_hit.add(id(other))

                # 얼음에 부딪힌 적은 기존 규칙대로 피해를 받음
                if other["state"] == "alive" and len(settings.ENEMY_TYPES[other["kind"]]["faces"]) > 1 :
                    damage_enemy(other, now)
                else :
                    kill_enemy(other, now)

                # 적을 공격한 얼음도 즉시 깨짐
                shatter_enemy(enemy, now)
                break


# ---------------------------------------------------------------- 피격 판정

# 투명한 부분을 제외한 실제 그림끼리 겹치는지 확인
def is_touching(image1, rect1, image2, rect2) :
    if not rect1.colliderect(rect2) :
        return False
    offset = (rect2.x - rect1.x, rect2.y - rect1.y)
    return assets.get_mask(image1).overlap(assets.get_mask(image2), offset) is not None


# 이 무기에 닿은 첫 번째 대상 (적 또는 퍼플 폭탄)을 찾음
def find_target(image, rect, skip = None) :
    for enemy in enemies :
        if enemy["state"] not in ("alive", "frozen") :
            continue
        if skip is not None and id(enemy) in skip :
            continue
        if is_touching(body_image(enemy), enemy["rect"], image, rect) :
            return enemy

    for shot in enemy_shots :
        if shot["attack"] != "bomb" or shot["dead"] :
            continue
        if skip is not None and id(shot) in skip :
            continue
        if is_touching(shot["image"], shot["rect"], image, rect) :
            return shot

    return None


# 무기에 맞은 대상의 반응
def hit_target(target, weapon_name, now) :
    # 퍼플 폭탄은 맞으면 폭발
    if "attack" in target :
        start_bomb_explosion(target, now, give_score = True)
    # 얼어 있는 적은 맞아도 피해를 입지 않음
        # 얼어 있는 적은 크라이오 볼을 제외한 무기에 맞으면 깨짐
    elif target["state"] == "frozen" :
        if weapon_name != "cryo_ball" :
            shatter_enemy(target, now)
    # 크라이오 볼은 체력을 깎는 대신 얼림
    elif weapon_name == "cryo_ball" :
        freeze_enemy(target, now)
    else :
        damage_enemy(target, now)


# 목록 안에 바로 그 탄환이 아직 남아 있는지 확인 (폭발로 날아갔을 수 있음)
def still_in(projectiles, projectile) :
    return any(item is projectile for item in projectiles)


# 플레이어 무기 목록
def get_player_projectiles() :
    return [
        ("bullet", weapons.bullets),
        ("beam", weapons.beams),
        ("thermo_ball", weapons.thermo_balls),
        ("boomerang", weapons.boomerangs),
        ("spark", weapons.sparks),
        ("cryo_ball", weapons.cryo_balls)
    ]


# 플레이어 무기의 이미지와 충돌 영역 가져오기
def get_projectile_image_rect(weapon_name, projectile) :
    if weapon_name == "bullet" :
        return assets.bullet, projectile

    return projectile["image"], projectile["rect"]


# 플레이어 무기 하나 제거
def remove_projectile(projectiles, projectile) :
    projectiles[:] = [
        item for item in projectiles
        if item is not projectile
    ]


# 그린과 시안의 탄환이 사라질 때 별 생성
def destroy_enemy_shot(shot, now) :
    if shot["dead"] :
        return

    shot["dead"] = True

    if shot["kind"] in ("green", "cyan") :
        add_shot_score(shot)

    assets.enemy_death_sound.play()
    add_blast_star_effect(shot["rect"].center, now)


# 그린·시안 탄환, 퍼플 폭탄과 핑크 레이저의 충돌 판정
def check_enemy_shot_hits(now) :
    projectiles = get_player_projectiles()

    for shot in enemy_shots :
        if shot["dead"] :
            continue

        # 퍼플 폭탄과 얼음이 충돌하면 얼음은 깨지고 폭탄은 폭발
        if shot["attack"] == "bomb" :
            for enemy in list(enemies) :
                if enemy["state"] != "frozen" :
                    continue

                if is_touching(
                    shot["image"], shot["rect"],
                    body_image(enemy), enemy["rect"]
                ) :
                    shatter_enemy(enemy, now)
                    start_bomb_explosion(shot, now, give_score = True)
                    break

            continue

        # 그린과 시안의 탄환
        if shot["kind"] in ("green", "cyan") :

            # 얼어 있는 적과 충돌하면 탄환만 제거
            for enemy in enemies :
                if enemy["state"] != "frozen" :
                    continue

                if is_touching(
                    shot["image"], shot["rect"],
                    body_image(enemy), enemy["rect"]
                ) :
                    destroy_enemy_shot(shot, now)
                    break

            if shot["dead"] :
                continue

            # 플레이어 무기와 충돌하면 서로 제거
            for weapon_name, weapon_list in projectiles :
                for projectile in list(weapon_list) :
                    if not still_in(weapon_list, projectile) :
                        continue

                    image, rect = get_projectile_image_rect(
                        weapon_name, projectile
                    )

                    if is_touching(
                        shot["image"], shot["rect"],
                        image, rect
                    ) :
                        remove_projectile(weapon_list, projectile)
                        destroy_enemy_shot(shot, now)
                        break

                if shot["dead"] :
                    break

        # 핑크의 레이저
        elif shot["kind"] == "pink" :
            # 얼어 있는 적과 충돌하면 얼음 깨뜨리기
            for enemy in list(enemies) :
                if enemy["state"] != "frozen" :
                    continue

                if is_touching(
                    shot["image"], shot["rect"],
                    body_image(enemy), enemy["rect"]
                ) :
                    shatter_enemy(enemy, now)

            # 플레이어 무기만 제거하고 레이저는 그대로 유지
            for weapon_name, weapon_list in projectiles :
                for projectile in list(weapon_list) :
                    if not still_in(weapon_list, projectile) :
                        continue

                    image, rect = get_projectile_image_rect(
                        weapon_name, projectile
                    )

                    if is_touching(
                        shot["image"], shot["rect"],
                        image, rect
                    ) :
                        remove_projectile(weapon_list, projectile)


# 닿으면 사라지는 무기들의 피격 판정
def check_disappearing_hits(projectiles, weapon_name, now) :
    # 판정 도중 폭발이 탄환을 날려 버릴 수 있으므로 복사본을 돌며 실제 목록에서 직접 제거
    for projectile in list(projectiles) :
        if not still_in(projectiles, projectile) :
            continue

        # 불렛은 Rect만 저장되어 있으므로 이미지를 따로 지정
        if weapon_name == "bullet" :
            image, rect = assets.bullet, projectile
        else :
            image, rect = projectile["image"], projectile["rect"]

        target = find_target(image, rect)
        if target is not None :
            projectiles[:] = [item for item in projectiles if item is not projectile]
            hit_target(target, weapon_name, now)


# 모든 무기와 적의 피격 판정
def check_hits() :
    now = settings.game_time

    # 적 탄환과 플레이어 무기의 충돌
    check_enemy_shot_hits(now)

    # 폭발로 탄환 목록이 바뀔 수 있으므로 무기 종류마다 차례로 판정
    check_disappearing_hits(weapons.bullets, "bullet", now)
    check_disappearing_hits(weapons.beams, "beam", now)
    check_disappearing_hits(weapons.thermo_balls, "thermo_ball", now)
    check_disappearing_hits(weapons.boomerangs, "boomerang", now)
    check_disappearing_hits(weapons.sparks, "spark", now)
    check_disappearing_hits(weapons.cryo_balls, "cryo_ball", now)

    enemies[:] = [enemy for enemy in enemies if enemy["state"] != "dead"]
    enemy_shots[:] = [shot for shot in enemy_shots if not shot["dead"]]
    

# ---------------------------------------------------------------- 제트 피격, 게임 오버 판정


# 살아 있는 적 몸이나 적 탄환이 제트에 닿으면 제트 체력 1 감소
# 몸으로 부딪힌 적은 쓰러지고, 닿은 탄환은 사라짐 (폭탄은 그 자리에서 폭발)
# 얼어 있는 적은 밀기만 하고, 폭발 직전의 인디고는 피해를 주지 않음
def check_jet_hits() :
    if player.is_invincible() :
        return

    now = settings.game_time
    jet_image = player.get_jet_image()
    jet_image, jet_rect = player.get_jet_hitbox(jet_image)

    # 인디고와 퍼플 폭발에 닿으면 피해
    for effect in effects :
        if not effect.get("orbit") :
            continue

        if settings.game_time - effect["start_time"] >= effect["interval"] :
            continue

        center = p.math.Vector2(effect["center"])

        # 제트 사각형과 폭발 원의 충돌 판정
        closest_x = max(jet_rect.left, min(center.x, jet_rect.right))
        closest_y = max(jet_rect.top, min(center.y, jet_rect.bottom))

        if center.distance_to((closest_x, closest_y)) <= effect["radius"] :
            player.take_hit()
            return

    for enemy in enemies :
        if enemy["state"] == "alive" and is_touching(enemy["image"], enemy["rect"], jet_image, jet_rect) :
            player.take_hit()
            kill_enemy(enemy, now)
            return

    for shot in enemy_shots :
        if not shot["dead"] and is_touching(shot["image"], shot["rect"], jet_image, jet_rect) :
            player.take_hit()

            if shot["attack"] == "bomb" :
                start_bomb_explosion(shot, now)
            else :
                destroy_enemy_shot(shot, now)

            return


# 이미지의 투명한 아래쪽 여백을 뺀 실제 그림의 맨 아래 위치 (이미지 위쪽 기준)
visible_bottom_cache = {}


def visible_bottom(image) :
    bottom = visible_bottom_cache.get(image)
    if bottom is None :
        parts = assets.get_mask(image).get_bounding_rects()
        bottom = parts[0].unionall(parts[1:]).bottom
        visible_bottom_cache[image] = bottom
    return bottom


# 살아 있는 적의 실제 그림이 화면 바닥에 닿았는지 확인
def enemy_reached_bottom() :
    for enemy in enemies :
        if enemy["state"] == "alive" :
            if enemy["rect"].top + visible_bottom(enemy["image"]) >= settings.SCREEN_HEIGHT :
                return True
    return False


# 화면의 적, 적 탄환, 효과를 모두 없앰
def clear_all() :
    enemies.clear()
    enemy_shots.clear()
    effects.clear()
    death_effects.clear()


# 다시 시작할 때 적 상태를 처음으로 되돌림
def reset() :
    global next_spawn_time
    clear_all()
    next_spawn_time = settings.game_time


# ---------------------------------------------------------------- 그리기

# 적, 적 탄환, 효과 그리기
def draw(screen) :
    now = settings.game_time

    for enemy in enemies :
        screen.blit(enemy["image"], enemy["rect"])
        # 얼어 있는 적은 얼음을 덮어 그림
        if enemy["state"] == "frozen" :
            screen.blit(body_image(enemy), enemy["rect"])

    for shot in enemy_shots :
        screen.blit(shot["image"], shot["rect"])

    for effect in effects :
        if effect.get("orbit") :
            draw_orbit(screen, effect, now)
        else :
            frame_index = (now - effect["start_time"]) // effect["interval"]
            frame_index = min(frame_index, len(effect["frames"]) - 1)
            image = effect["frames"][frame_index]
            screen.blit(image, image.get_rect(center = effect["center"]))

    draw_death_effects(screen, now)
