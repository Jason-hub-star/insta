"""클투 공개 캐러셀의 정보 구성에서 출발한 사진 교체형 카드."""


def register(c, txt, pic, rect, line, tag):
    ink = '#173D31'
    cream = '#FBF8EF'
    white = '#FFFFFF'
    pale = '#E8F1E4'
    lime = '#D7EEA5'
    rose = '#F3DBD2'
    muted = '#62766A'

    def options():
        txt(20, 18, '선택지를 비교해요', 26)
        txt(21, 54, '확인한 조건을 아래에 적어주세요', 11, muted, 'm')
        pic(0, 20, 85, 320, 76)
        for x, title in [(20, '선택 A'), (184, '선택 B')]:
            rect(x, 174, 156, 74, white, 8)
            txt(x + 12, 186, title, 15, ink, width=130)
            txt(x + 12, 215, '가격 입력', 15, ink, 'm', width=130)
        line(20, 266, 340, 266, ink, 1)
        txt(22, 281, '포함', 13, ink, width=68)
        txt(104, 281, '포함 항목 입력', 13, ink, 'm')
        line(20, 313, 340, 313, ink, 1)
        txt(22, 329, '별도', 13, ink, width=68)
        txt(104, 329, '별도 항목 입력', 13, ink, 'm')
        txt(22, 389, '신청 안내를 여기에', 13, muted, 'm')

    def outcomes():
        txt(20, 18, '함께한 하루의 기록', 25)
        txt(21, 53, '확인된 결과를 하나씩 적어주세요', 11, muted, 'm')
        pic(0, 20, 82, 320, 133)
        for j, (label, value) in enumerate([('참여', '인원 입력'), ('활동', '내용 입력'), ('결과', '수치 입력')]):
            x = 20 + j * 108
            rect(x, 235, 100, 84, white, 7)
            txt(x + 9, 247, label, 11, muted, 'm', width=82)
            txt(x + 9, 279, value, 14, ink, width=82)
        line(22, 345, 338, 345, '#AAC6AE', 1)
        txt(22, 365, '전달 대상과 기준일을 적어요', 13, ink, 'm')

    def feature():
        txt(20, 19, '자세히 살펴봐요', 25)
        txt(21, 54, '손에 닿는 작은 부분까지', 11, muted, 'm')
        pic(0, 20, 83, 320, 224)
        rect(20, 307, 320, 87, ink, 0)
        txt(35, 321, 'POINT', 10, lime)
        txt(35, 342, '이 부분의 이름', 20, white)
        txt(35, 374, '확인한 특징 한 줄', 12, white, 'm')

    def measurement():
        txt(20, 18, '크기를 확인해요', 25)
        txt(21, 53, '실측 위치와 치수를 함께', 11, muted, 'm')
        pic(0, 20, 81, 320, 166)
        line(32, 226, 327, 226, ink, 1)
        line(32, 217, 32, 235, ink, 1)
        line(327, 217, 327, 235, ink, 1)
        tag(125, 196, '측정 위치', white, ink, 10)
        txt(20, 267, '사이즈', 12, muted, 'm', width=112)
        txt(142, 267, '둘레', 12, muted, 'm', width=100)
        txt(254, 267, '길이', 12, muted, 'm', width=86)
        for j, value in enumerate(['첫째', '둘째']):
            y = 296 + j * 43
            line(20, y, 340, y, '#B2C8B1', 1)
            txt(20, y + 12, value, 13, width=112)
            txt(142, y + 12, '치수 입력', 12, ink, 'm', width=100)
            txt(254, y + 12, '치수 입력', 12, ink, 'm', width=86)
        txt(20, 397, '단위와 측정 방법을 확인해요', 11, muted, 'm')

    def place_details():
        txt(20, 18, '함께 걷는 이곳', 26)
        txt(21, 54, '장소 이름을 입력해요', 11, muted, 'm')
        pic(0, 20, 82, 320, 171)
        pic(1, 20, 265, 154, 104)
        pic(2, 186, 265, 154, 104)
        txt(20, 381, '장면 하나', 13, width=154)
        txt(186, 381, '장면 둘', 13, width=154)

    def keyword():
        txt(20, 18, '함께 알아보는 말', 11, muted, 'm')
        txt(20, 47, '키워드 입력', 30)
        rect(20, 96, 62, 5, '#8AB981')
        txt(20, 116, '뜻을 한 문장으로 적어요', 17, ink, 'm')
        pic(0, 20, 164, 320, 176)
        txt(20, 365, '실제 사례나 출처를 적어요', 13, ink, 'm')

    def two_profiles():
        txt(20, 18, '오늘의 두 이야기', 25)
        txt(21, 53, '만난 사람과 친구를 소개해요', 11, muted, 'm')
        for j, (name, subtitle) in enumerate([('이름 하나', '소개 한 줄'), ('이름 둘', '소개 한 줄')]):
            x = 20 + j * 164
            pic(j, x, 84, 156, 192)
            txt(x, 296, name, 19, width=156)
            txt(x, 328, subtitle, 12, muted, 'm', width=156)
            line(x, 361, x + 156, 361, '#AEC7B0', 1)
        txt(20, 390, '함께한 장면을 기억해요', 12, ink, 'm')

    def itinerary():
        txt(20, 18, '우리의 하루', 26)
        txt(21, 54, '시간과 장소를 바꿔 넣어보세요', 11, muted, 'm')
        pic(0, 20, 84, 320, 117)
        entries = [('첫 장면', '장소 입력'), ('다음 장면', '시간 입력'), ('마지막 장면', '장소 입력')]
        for j, (title, detail) in enumerate(entries):
            y = 218 + j * 53
            rect(20, y + 8, 9, 9, '#7FAF83', 5)
            if j < 2:
                line(24, y + 20, 24, y + 54, '#A5C5A5', 1)
            txt(43, y + 4, title, 15, width=144)
            txt(197, y + 5, detail, 13, muted, 'm', width=143)

    definitions = [
        ('B61', '선택지와 포함 항목', '선택지와 포함·별도 항목을 나란히 비교한다.', '사진 한 장 · 선택지 두 개 · 가격 · 포함·별도', 1, 'DgOtA2HmqPJ', 5, options, pale, '선택지별 이름과 가격을 위에 두고 포함·별도 항목을 같은 선에 정렬한다.'),
        ('B62', '함께한 결과 카드', '활동 사진과 확인된 결과 항목을 연결한다.', '사진 한 장 · 참여 · 활동 · 결과 · 기준일', 1, 'DgZY4pYGnnW', 2, outcomes, pale, '현장 사진 아래 참여·활동·결과를 같은 크기의 카드에 배치한다.'),
        ('B63', '기능 하나 자세히', '사진에 기능 하나와 짧은 설명을 붙인다.', '제품 사진 · 기능명 · 설명', 1, 'DgV6FNrmiTO', 4, feature, cream, '제품 사진 아래 짙은 띠에 기능명과 짧은 설명을 같은 위치에 둔다.'),
        ('B64', '실측과 크기 안내', '사진의 측정 위치와 크기 표를 함께 보여준다.', '실측 사진 · 측정 위치 · 크기 두 줄 · 단위', 1, 'DgV6FNrmiTO', 10, measurement, cream, '사진의 측정 위치와 크기 표를 연결하고 단위를 함께 쓴다.'),
        ('B65', '장소 전경과 두 장면', '장소 전경과 가까운 장면을 함께 소개한다.', '전경 사진 · 상세 사진 두 장 · 이름', 3, 'DgWZpnxmr-6', 4, place_details, cream, '전경 한 장 아래에 작은 상세 사진 두 장과 각각의 이름을 놓는다.'),
        ('B66', '키워드와 사례', '키워드의 뜻과 이를 보여 주는 사진을 짝짓는다.', '키워드 · 정의 · 사례 사진 · 출처', 1, 'DgXB42IGmQ1', 4, keyword, white, '키워드와 설명을 위쪽에 정렬하고 아래에 사례 사진과 근거를 둔다.'),
        ('B67', '나란한 두 소개', '두 사람이나 장면을 같은 크기로 소개한다.', '사진 두 장 · 이름 두 개 · 짧은 소개', 2, 'CqAUQayS9N4', 2, two_profiles, cream, '두 인물 사진과 이름·소개를 동일한 폭으로 나란히 배치한다.'),
        ('B68', '사진과 하루 동선', '한 장의 사진 아래 이동이나 활동 순서를 적는다.', '대표 사진 · 순서 세 줄 · 장소 또는 시간', 1, 'CyVtA1PStic', 4, itinerary, rose, '대표 사진 뒤에 세 장면의 순서와 장소·시간을 같은 줄에 적는다.'),
    ]
    refs = {}
    recipes = {}
    for card_id, title, use, fields, count, post_id, slide, draw, bg, recipe in definitions:
        key = f'cltoo-{post_id}-{slide}'
        refs[key] = {'title': f'{title} 구성 참고', 'url': f'https://www.instagram.com/p/{post_id}/?img_index={slide}', 'note': recipe}
        recipes[card_id] = recipe
        c(card_id, '', title, use, fields, count, key, draw, bg)
    return refs, recipes
