"""클투 표지의 정보 밀도와 사진 배열을 교체형 레이어로 재구성한다."""


def register(c, txt, pic, rect, line, tag, shade):
    ink = '#163D33'
    dark = '#142921'
    white = '#FFFFFF'
    cream = '#FBF8EF'
    lime = '#C6EF98'
    red = '#71383F'

    def card_collection():
        for j in range(5):
            x = [31, 132, 233, 81, 182][j]
            y = [42, 42, 42, 166, 166][j]
            rect(x - 3, y - 3, 90, 110, white, 2)
            pic(j, x, y, 84, 104)
        txt(21, 294, '이번에 모은 장면', 11, '#F3D9CC', 'm', 300)
        txt(21, 322, '다시 꺼내 보는', 25, white, 'b', 320)
        txt(21, 358, '우리의 순간들', 27, white, 'b', 320)
        txt(21, 405, '함께한 장면을 한 장씩 담아요', 10, '#F3D9CC', 'm', 310)

    c('B69', '', '다섯 장의 작은 카드', '사진 다섯 장을 두 줄로 모아 이야기를 시작한다.',
      '사진 다섯 장 · 설명 · 제목 두 줄', 5, 'cltoo-DS6dcovE2LK', card_collection, red)

    def twelve_choices():
        txt(18, 20, '우리에게 필요한 열두 가지', 23, white, 'b', 324, '가운데')
        for j in range(12):
            x = 22 + (j % 3) * 107
            y = 65 + (j // 3) * 87
            rect(x, y, 94, 79, cream, 11)
            pic(j, x + 5, y + 5, 84, 49)
            txt(x + 4, y + 61, f'항목 {j + 1}', 9, ink, 'b', 86, '가운데')
        txt(18, 426, '사진과 이름을 바꿔 채워요', 10, '#D9E7DA', 'm', 324, '가운데')

    c('B70', '', '열두 칸 사진 진열', '사진 열두 장을 같은 크기로 정리하고 이름을 붙인다.',
      '사진 열두 장 · 제목 · 항목 이름', 12, 'cltoo-DSo_CcIkyrg', twelve_choices, dark)

    def featured_objects():
        pic(0, 68, 35, 224, 228)
        for j, (x, y) in enumerate([(12, 23), (279, 46), (18, 169)]):
            rect(x - 3, y - 3, 74, 74, white, 7)
            pic(j + 1, x, y, 68, 68)
        tag(220, 235, '이것도 챙겨요', white, ink, 9)
        shade(270, 180)
        txt(18, 310, '우리의 산책 가방', 11, white, 'm', 320)
        txt(18, 339, '산책 나갈 때', 25, white, 'b', 320)
        txt(18, 377, '꼭 챙기는 건?', 22, white, 'b', 320)

    c('B71', '', '주인공과 물건 세 가지', '중앙 장면 곁에 작은 물건 사진을 놓고 질문을 붙인다.',
      '중심 사진 · 물건 사진 세 장 · 말풍선 · 제목', 4, 'cltoo-DSmbS9bk3ro', featured_objects, '#28493B')

    def big_type_small_photo():
        txt(20, 56, '우리의', 24, ink, 'b', 320, '가운데')
        txt(20, 98, '반려생활', 38, ink, 'b', 320, '가운데')
        txt(20, 152, '작은 질문', 38, '#D57D43', 'b', 320, '가운데')
        txt(20, 205, '서로의 하루를 물어봐요', 14, ink, 'm', 320, '가운데')
        rect(114, 252, 132, 132, '#E4F0DC', 66)
        pic(0, 130, 268, 100, 100)
        txt(20, 405, '한 문장으로 이야기해 주세요', 11, ink, 'm', 320, '가운데')

    c('B72', '', '큰 제목과 작은 사진', '넉넉한 여백에 큰 제목과 작은 사진을 가운데 놓는다.',
      '사진 한 장 · 제목 세 줄 · 질문', 1, 'cltoo-DSkJ_Ctk9Ww', big_type_small_photo, cream)

    def map_and_note():
        pic(0, 0, 0, 360, 450)
        shade(260, 190)
        rect(22, 107, 148, 119, white, 8)
        pic(1, 27, 112, 138, 109)
        tag(185, 159, '이쪽으로 가요', white, ink, 10)
        txt(18, 293, '함께 걷는 길', 11, lime, 'b', 320)
        txt(18, 320, '우리 동네', 25, white, 'b', 320)
        txt(18, 357, '산책 지도를 열어요', 22, white, 'b', 320)
        txt(18, 406, '장소와 동반 조건을 확인해요', 10, white, 'm', 320)

    c('B73', '', '현장 사진과 작은 지도', '현장 사진에 지도 이미지와 위치 설명을 겹쳐 놓는다.',
      '현장 사진 · 지도 사진 · 짧은 말풍선 · 제목', 2, 'cltoo-DSV1XfNk8Pa', map_and_note, cream)

    def ticket_and_label():
        pic(0, 0, 0, 360, 450)
        shade(0, 210, top=True)
        txt(18, 27, '같이 쓰는 기록', 11, white, 'm', 320)
        txt(18, 54, '손에 쥔 작은', 25, white, 'b', 320)
        txt(18, 90, '기억을 소개해요', 23, white, 'b', 320)
        tag(171, 284, '우리의 이름표', white, ink, 10)
        tag(30, 353, '그날의 기억', lime, ink, 10)

    c('B74', '', '손에 든 물건과 라벨', '물건이 크게 보이는 사진에 두 개의 짧은 라벨을 놓는다.',
      '사진 한 장 · 제목 두 줄 · 라벨 두 개', 1, 'cltoo-DSUtg3rE-aO', ticket_and_label, cream)

    def travel_band():
        pic(0, 0, 0, 360, 450)
        rect(0, 0, 360, 29, '#E4CC70')
        txt(19, 9, '오늘의 산책', 10, ink, 'b', 180)
        txt(232, 9, '장소 입력', 10, ink, 'm', 108, '오른쪽')
        shade(48, 270, top=True)
        txt(20, 100, '함께 떠나는', 24, white, 'b', 320, '가운데')
        txt(20, 137, '반려 여행', 35, white, 'b', 320, '가운데')
        rect(119, 188, 122, 23, cream, 2)
        txt(119, 194, '우리의 목적지', 10, ink, 'b', 122, '가운데')

    c('B75', '', '상단 색띠와 여행 제목', '사진 위에 색띠와 큰 제목을 가운데 모아 장소를 소개한다.',
      '사진 한 장 · 상단 이름 · 장소 · 제목 두 줄', 1, 'cltoo-CzIiuXnr3OC', travel_band, cream)

    def floating_quote():
        pic(0, 0, 0, 360, 450)
        shade(50, 335, top=True)
        txt(22, 99, '“여기서 한참', 21, white, 'b', 316)
        txt(35, 143, '냄새를 맡더라고요.”', 23, white, 'b', 305)
        txt(18, 203, '다들 어디서', 20, lime, 'b', 318)
        txt(40, 243, '오래 머물렀어요?', 20, lime, 'b', 300)
        txt(24, 316, '함께한 사람의 한마디', 10, white, 'm', 300)
        txt(24, 336, '날짜 또는 장소', 10, white, 'm', 300)

    c('B76', '', '사진 위 흩어진 한마디', '하나의 사진 위에 인용문을 여러 줄로 나누어 놓는다.',
      '사진 한 장 · 짧은 인용문 · 출처와 날짜', 1, 'cltoo-DA92p5xSe2S', floating_quote, cream)

    refs = {
        'cltoo-DS6dcovE2LK': ('다섯 장의 작은 카드', 'DS6dcovE2LK', '어두운 붉은 배경에 다섯 카드를 두 줄로 배치한 표지'),
        'cltoo-DSo_CcIkyrg': ('열두 칸 사진 진열', 'DSo_CcIkyrg', '검은 배경에 열두 이미지와 항목명을 정리한 표지'),
        'cltoo-DSmbS9bk3ro': ('주인공 주변 물건', 'DSmbS9bk3ro', '중앙 인물 주변에 물건과 설명을 배치한 표지'),
        'cltoo-DSkJ_Ctk9Ww': ('흰 바탕의 큰 활자', 'DSkJ_Ctk9Ww', '밝은 바탕에 큰 제목과 작은 그림을 놓은 표지'),
        'cltoo-DSV1XfNk8Pa': ('장소 사진과 지도', 'DSV1XfNk8Pa', '배경 사진에 지도와 짧은 주석을 결합한 표지'),
        'cltoo-DSUtg3rE-aO': ('물건에 붙인 라벨', 'DSUtg3rE-aO', '물건을 든 사진 위에 짧은 설명을 겹친 표지'),
        'cltoo-CzIiuXnr3OC': ('여행 사진과 색띠', 'CzIiuXnr3OC', '풍경 위쪽 색띠와 중앙 여행 제목을 배치한 표지'),
        'cltoo-DA92p5xSe2S': ('사진 위 인용문', 'DA92p5xSe2S', '현장 사진에 여러 줄의 인용문을 놓은 표지'),
    }
    refs = {
        key: {'author': '클투', 'title': title,
              'url': 'https://www.instagram.com/p/' + shortcode + '/',
              'note': note, 'new': True}
        for key, (title, shortcode, note) in refs.items()
    }
    recipes = {
        'B69': '다섯 장면의 사진과 두 줄 제목을 바꾸어 지난 이야기를 모은다.',
        'B70': '열두 사진과 항목명을 같은 크기로 채워 한눈에 비교한다.',
        'B71': '중심 장면과 관련 물건 세 장을 따로 넣고 질문을 덧붙인다.',
        'B72': '짧은 제목을 크게 두고 작은 사진과 질문을 바꾼다.',
        'B73': '장소 사진과 지도 이미지를 넣고 실제 이용 조건을 확인해 적는다.',
        'B74': '크게 찍은 물건 사진 위로 설명 라벨을 옮기고 제목을 적는다.',
        'B75': '장소 사진과 상단 색띠를 조합해 여행이나 산책 이름을 보여 준다.',
        'B76': '현장 사진과 당사자가 확인한 인용문, 출처를 넣는다.',
    }
    return refs, recipes
