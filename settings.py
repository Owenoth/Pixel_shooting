# 화면 설정
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 제트 이동 설정
NORMAL_SPEED = 1.5
DASH_SPEED = 2.5
SPEAKING_SPEED = 0.3

# 제트 부스트(점프) 설정
BOOST_INTERVAL = 100
BOOST_DELAY = 250
BOOST_POWER = 12.5
GRAVITY = 0.5

# 불렛 설정
BULLET_SPEED = 8.5

# 빔 설정 (0도: 위쪽, 음수: 왼쪽 위, 양수: 오른쪽 위)
BEAM_SPEED = 8.5
BEAM_ANGLES = [-45, -30, -15, 0, 15, 30, 45]
BEAM_SHOT_INTERVAL = 75 # 7발 사이의 발사 간격 (밀리초)
BEAM_LIFETIME = 400 # 각 빔이 사라질 때까지의 시간 (밀리초)
BEAM_SOUND_DURATION = 150 # 각 빔의 효과음 재생 시간 (밀리초)

# 테르모 볼 설정 (0도 : 위쪽, 음수 : 왼쪽 위, 양수 : 오른쪽 위)
THERMO_BALL_SPEED = 8.5
THERMO_BALL_ANGLES = [0, -15, 15] # i: 중앙, 왼쪽, 오른쪽
THERMO_BALL_ANGLES2 = [0, 15, -15] # k: 중앙, 오른쪽, 왼쪽
THERMO_BALL_SHOT_INTERVAL = 50 # 3발 사이의 발사 간격 (밀리초)
THERMO_BALL_FRAME_INTERVAL = 100 # 방향별 두 이미지가 바뀌는 간격 (밀리초)
THERMO_BALL_LIFETIME = 350 # 각 테르모 볼이 사라질 때까지의 시간 (밀리초)
THERMO_BALL_SOUND_DURATION = 1000 # 각 테르모 볼의 효과음 재생 시간 (밀리초)

# 부메랑 설정
BOOMERANG_SPEED = 12.5 # 처음 발사 속도와 돌아올 때의 최대 속도
BOOMERANG_RANGE = 300 # 되돌아오기 전까지 날아가는 거리 (픽셀)
BOOMERANG_FRAME_INTERVAL = 30 # 이미지가 바뀌는 간격 (밀리초)
# 설정한 거리 부근에서 방향이 바뀌도록 감속량 계산
BOOMERANG_ACCELERATION = BOOMERANG_SPEED * BOOMERANG_SPEED / (2 * BOOMERANG_RANGE)

# 스파크 설정 (0도: 위쪽, 음수: 왼쪽 위, 양수: 오른쪽 위)
SPARK_SPEED = 8.5
SPARK_ANGLES = [-45, 45, 135, -135]
SPARK_ANGLES2 = [45, -45, -135, 135]
SPARK_SHOT_INTERVAL = 50 # 4발 사이의 발사 간격 (밀리초)
SPARK_LIFETIME = 250 # 각 스파크가 사라질 때까지의 시간 (밀리초)
SPARK_SOUND_DURATION = 50 # 각 스파크의 효과음 재생 시간 (밀리초)

# 크라이오 볼 설정
CRYO_BALL_SPEED = 2.5
CRYO_BALL_LIFETIME = 950 # 각 크라이오 볼이 사라질 때까지의 시간 (밀리초)
CRYO_BALL_SOUND_DURATION = 1000 # 각 크라이오 볼의 효과음 재생 시간 (밀리초)

WEAPON_TYPES = {
    "bullet" : {"delay" : 500, "abnormal" : False},
    "beam" : {"delay" : 1000, "abnormal" : True},  # 7번째 발사 후 쿨타임 (밀리초)
    "thermo_ball" : {"delay" : 100, "abnormal" : True},
    "boomerang" : {"delay" : 750, "abnormal" : False},
    "spark" : {"delay" : 50, "abnormal" : True},
    "cryo_ball" : {"delay" : 200, "abnormal" : False}
}

# 적 설정
ENEMY_SPAWN_INTERVAL = [(0, (1500, 3000)), (250, (1000, 2000)), (1000, (500, 1000))]  # 적이 등장하는 간격 (밀리초)
ENEMY_HIT_DURATION = 120 # 피격 이미지를 보여주는 시간 (밀리초)
ENEMY_BLINK_DURATION = 150 # 눈을 감는 시간 (밀리초)
ENEMY_BLINK_MIN_INTERVAL = 1500 # 눈 깜빡임 사이 최소 간격 (밀리초)
ENEMY_BLINK_MAX_INTERVAL = 4000 # 눈 깜빡임 사이 최대 간격 (밀리초)
ENEMY_EXPLODE_FRAME_INTERVAL = 80 # 쓰러질 때 폭발 이미지가 바뀌는 간격 (밀리초)
ENEMY_SPEED = 0.5 # 라임을 제외한 모든 적이 내려오는 속도 (픽셀/프레임)

# 적 종류
# faces : 체력 1, 2, 3...일 때의 표정 이미지 이름 (개수가 곧 체력)
# speed : 내려오는 속도 (픽셀/프레임)
# attack : 공격 방식 (None, "orb", "bomb", "laser"), shots : 한 번에 연사하는 발 수
ENEMY_TYPES = {
    "red" : {"faces" : ["Red"], "speed" : ENEMY_SPEED, "attack" : None, "score" : 10},
    "orange" : {"faces" : ["Orange-1", "Orange"], "speed" : ENEMY_SPEED, "attack" : None, "score" : 20},
    "yellow" : {"faces" : ["Yellow-2", "Yellow-1", "Yellow"], "speed" : ENEMY_SPEED, "attack" : None, "score" : 30},
    "lime" : {"faces" : ["Lime"], "speed" : 1, "attack" : None, "score" : 15},
    "green" : {"faces" : ["Green"], "speed" : ENEMY_SPEED, "attack" : "orb", "shots" : 1, "score" : 15},
    "cyan" : {"faces" : ["Cyan"], "speed" : ENEMY_SPEED, "attack" : "orb", "shots" : 2, "score" : 20},
    "indigo" : {"faces" : ["Indigo"], "speed" : ENEMY_SPEED, "attack" : None, "score" : 15},
    "purple" : {"faces" : ["Purple"], "speed" : ENEMY_SPEED, "attack" : "bomb", "shots" : 1, "score" : 25},
    "pink" : {"faces" : ["Pink"], "speed" : ENEMY_SPEED, "attack" : "laser", "shots" : 1, "score" : 30}
}

# 적 공격 설정
ENEMY_FIRST_SHOT_DELAY = (500, 1200) # 화면에 들어온 뒤 첫 공격까지의 시간 범위 (밀리초)
ENEMY_SHOOT_INTERVAL = 2000 # 공격 사이의 간격 (밀리초)
ENEMY_BURST_INTERVAL = 750 # 연사할 때 발 사이의 간격 (밀리초)
ENEMY_SHOT_SPEED = {"orb" : 3.0, "bomb" : 3.0, "laser" : 4.5} # 적 탄환이 내려오는 속도
ENEMY_SHOT_SCORE = {"orb" : 5, "bomb" : 10} # 적 탄환이 주는 점수

# 퍼플 폭탄 설정
BOMB_GROUND_Y = 550 # 폭탄이 이 높이에 닿으면 폭발
BOMB_BLAST_RADIUS = 90 # 폭발이 플레이어 탄환을 날려 버리는 반경 (픽셀)
BOMB_EXPLODE_DURATION = 1000 # 폭발 이미지를 보여주는 시간 (밀리초)

# 인디고 폭발 설정
INDIGO_EXPLODE_FRAME_INTERVAL = 15 # 폭발 직전 이미지가 바뀌는 간격 (밀리초)
INDIGO_BLAST_RADIUS = 90 # 폭발이 플레이어 탄환과 적을 날려 버리는 반경 (픽셀)
INDIGO_BLAST_DURATION = 1000 # 폭발 효과를 보여주는 시간 (밀리초)
INDIGO_ORBIT_RADIUS = 60 # 연기가 가운데에서 떨어져 도는 거리 (픽셀)
INDIGO_CENTER_ORBIT_RADIUS = 10 # 폭발 이펙트가 가운데에서 떨어져 도는 거리 (픽셀)
INDIGO_ORBIT_SPEED = 750 # 연기가 도는 속도 (도/초, 720이면 1초에 2바퀴)

# 크라이오 볼 빙결 설정
FREEZE_DURATION = 3000 # 얼어 있다가 깨질 때까지의 시간 (밀리초)
FROZEN_PUSH_SPEED = 10 # 제트가 밀었을 때 얼음이 날아가는 속도 (픽셀/프레임)
CRYO_CRYSTAL_FRAME_INTERVAL = 100 # 얼음이 깨지는 이미지가 바뀌는 간격 (밀리초)

# 제트 체력 설정
JET_HITBOX_SCALE = 0.75 #제트의 히트박스 크기
JET_HP = 3 # 제트의 체력
JET_INVINCIBLE_DURATION = 3000 # 맞은 뒤 무적 시간 (밀리초)
JET_BLINK_INTERVAL = 50 # 무적 동안 제트가 깜빡이는 간격 (밀리초)

# 배경 별 설정
STAR_COUNT = 30 # 배경 별 개수

# 게임 오버 설정
JET_EXPLODE_FRAME_INTERVAL = 200 # 제트 폭발 이미지가 바뀌는 간격 (밀리초)
JET_EXPLODE_SIZE = 200 # 제트 폭발 이미지 크기 (픽셀)
GAME_OVER_DELAY = 1200 # 제트가 터진 뒤 게임 오버 화면이 나올 때까지의 시간 (밀리초)

# 시간 설정
game_time = 0