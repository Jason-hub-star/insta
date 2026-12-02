"""클투 공개 게시물에서 확인한 구도를 사진 교체형 표지로 재구성한다."""


def register(c, txt, pic, rect, line, tag, shade):
    cream = '#FBF8EF'
    white = '#FFFFFF'
    ink = '#163D33'
    deep = '#102D24'
    lime = '#B7EF73'
    sage = '#C8DCCB'

    def center_chip():
        pic(0, 0, 0, 360, 450)
        shade(215, 235)
        rect(143, 305, 74, 21, white, 3)
        txt(143, 311, '오늘의 장면', 9, ink, 'b', 74, '가운데')
        txt(18, 343, '같이 보낸 오늘', 23, white, 'b', 324, '가운데')
        txt(18, 380, '다음 장면은?', 25, lime, 'b', 324, '가운데')

    c('B52', '', '중앙 두 줄과 작은 라벨', '사진 아래에 작은 라벨과 두 줄을 가운데 모은다.',
      '사진 한 장 · 분류 · 두 줄 제목', 1, 'cltoo-DgYzYZOiBsf', center_chip, cream)

    def upper_left():
        pic(0, 0, 0, 360, 450)
        shade(0, 210, top=True)
        txt(20, 26, '오늘의 기록', 11, lime, 'b')
        txt(20, 54, '같이 걷는', 27, white, 'b')
        txt(20, 94, '우리의 시간', 28, white, 'b')
        txt(20, 135, '장소와 장면을 입력해요', 10, white, 'm')

    c('B53', '', '사진 위 왼쪽 제목', '사진 위쪽의 빈 공간에 제목과 설명을 왼쪽으로 맞춘다.',
      '사진 한 장 · 분류 · 제목 두 줄 · 설명', 1, 'cltoo-DS00B4Uk7sl', upper_left, cream)

    def lower_left():
        pic(0, 0, 0, 360, 450)
        shade(215, 235)
        txt(20, 320, '한 장면의 기록', 11, lime, 'b')
        txt(20, 348, '이날 만난', 25, white, 'b')
        txt(20, 383, '작은 변화', 27, white, 'b')
        txt(20, 423, '장면에 관한 짧은 메모', 10, white, 'm')

    c('B54', '', '왼쪽 아래 작은 제호', '사진 아래 왼쪽에 작은 제호와 흰 제목을 나란히 둔다.',
      '사진 한 장 · 작은 제호 · 두 줄 제목 · 메모', 1, 'cltoo-DSrqt0Jk4ld', lower_left, cream)

    def roundel():
        pic(0, 0, 0, 360, 450)
        shade(215, 235)
        rect(118, 90, 124, 124, cream, 62)
        rect(124, 96, 112, 112, deep, 56)
        txt(124, 130, '같이', 23, white, 'b', 112, '가운데')
        txt(124, 163, '한 바퀴', 16, lime, 'b', 112, '가운데')
        rect(145, 309, 70, 21, white, 3)
        txt(145, 315, '오늘 기록', 9, ink, 'b', 70, '가운데')
        txt(18, 347, '우리의 발걸음', 23, white, 'b', 324, '가운데')
        txt(18, 382, '어디까지 갔을까?', 22, lime, 'b', 324, '가운데')

    c('B55', '', '원형 배지와 두 줄', '사진 중앙에 원형 배지를 얹고 아래에 제목을 둔다.',
      '사진 한 장 · 원형 배지 두 줄 · 분류 · 제목 두 줄', 1, 'cltoo-DdbDgWKGhCX', roundel, cream)

    def poster_question():
        rect(0, 0, 360, 450, deep)
        pic(0, 30, 20, 300, 278)
        rect(0, 298, 360, 152, deep)
        rect(142, 309, 76, 22, white, 3)
        txt(142, 315, '다녀온 이야기', 9, ink, 'b', 76, '가운데')
        txt(18, 347, '함께한 시간', 23, lime, 'b', 324, '가운데')
        txt(18, 382, '어떠셨나요?', 26, white, 'b', 324, '가운데')

    c('B56', '', '포스터와 질문', '포스터나 사진을 크게 넣고 아래에 의견을 묻는다.',
      '사진 또는 포스터 한 장 · 분류 · 질문 두 줄', 1, 'cltoo-DdNw4SJJXxI', poster_question, cream)

    def notice_overlay():
        pic(0, 0, 0, 360, 450)
        shade(220, 230)
        rect(188, 18, 153, 216, white, 5)
        pic(1, 195, 25, 139, 202)
        txt(20, 315, '확인해 주세요', 11, lime, 'b')
        txt(20, 342, '처음 오신다면', 23, white, 'b')
        txt(20, 377, '이곳을 살펴봐요', 22, white, 'b')
        txt(20, 415, '안내문과 현장 사진을 함께', 10, white, 'm')

    c('B57', '', '현장 사진과 안내문', '현장 사진 위에 안내문 사진을 겹치고 설명을 덧붙인다.',
      '현장 사진 · 안내문 사진 · 제목 두 줄 · 설명', 2, 'cltoo-DSqv3LOEzVZ', notice_overlay, cream)

    def checklist():
        txt(18, 15, '함께할 준비가', 23, ink, 'b')
        txt(18, 47, '되었나요?', 25, ink, 'b')
        for j in range(9):
            x = 16 + (j % 3) * 111
            y = 85 + (j // 3) * 112
            pic(j, x, y, 102, 75)
            rect(x, y + 80, 11, 11, ink, 1)
            rect(x + 2, y + 82, 7, 7, cream, 1)
            txt(x + 16, y + 81, f'항목 {j + 1}', 10, ink, 'b', 86)

    c('B58', '', '사진 아홉 칸 체크', '작은 사진 아홉 장과 확인할 이름을 한 장에 모은다.',
      '사진 아홉 장 · 제목 두 줄 · 항목 이름 아홉 개', 9, 'cltoo-DS8dkRTE0xK', checklist, cream)

    def speech_scene():
        pic(0, 0, 0, 360, 450)
        shade(215, 235)
        tag(16, 35, '어서 와요', white, ink, 12)
        tag(188, 91, '여기 봐요', lime, ink, 12)
        tag(43, 200, '같이 갈까?', cream, ink, 12)
        txt(18, 326, '작은 대화가', 23, white, 'b', 324, '가운데')
        txt(18, 365, '모이는 순간', 25, lime, 'b', 324, '가운데')
        txt(18, 408, '사진 속 장면을 짧게 적어요', 10, white, 'm', 324, '가운데')

    c('B59', '', '사진 속 말풍선 세 개', '하나의 사진에 짧은 말풍선을 여럿 옮겨 놓는다.',
      '사진 한 장 · 말풍선 세 개 · 제목 두 줄', 1, 'cltoo-DgXB42IGmQ1', speech_scene, cream)

    def triptych():
        for j in range(3):
            pic(j, j * 120, 0, 120, 267)
        rect(0, 267, 360, 183, deep)
        txt(18, 289, '우리의 하루', 11, lime, 'b')
        txt(18, 315, '세 장면으로', 26, white, 'b')
        txt(18, 352, '기록해요', 27, white, 'b')
        line(18, 394, 342, 394, '#769886', 1)
        txt(18, 405, '장소 입력', 11, white, 'm', 170)
        txt(200, 405, '날짜 입력', 11, white, 'm')

    c('B60', '', '세 장 가로 사진과 정보', '세 장을 가로로 연결하고 아래에 제목과 정보를 둔다.',
      '사진 세 장 · 두 줄 제목 · 장소 · 날짜', 3, 'cltoo-Cqusl0rSLR8', triptych, cream)

    refs = {
        'cltoo-DgYzYZOiBsf': ('가운데 두 줄과 분류표', 'DgYzYZOiBsf', '하단에 분류표와 두 줄 제목을 모은 표지'),
        'cltoo-DS00B4Uk7sl': ('사진 위 왼쪽 제목', 'DS00B4Uk7sl', '사진 위 왼쪽에 설명과 제목을 놓은 표지'),
        'cltoo-DSrqt0Jk4ld': ('사진 아래 왼쪽 제목', 'DSrqt0Jk4ld', '왼쪽 아래 작은 제호와 흰 제목을 놓은 표지'),
        'cltoo-DdbDgWKGhCX': ('중앙 배지와 두 줄', 'DdbDgWKGhCX', '사진 위 원형 표식과 하단 제목을 결합한 표지'),
        'cltoo-DdNw4SJJXxI': ('포스터 위 후기 질문', 'DdNw4SJJXxI', '포스터와 후기 질문을 함께 보여 주는 표지'),
        'cltoo-DSqv3LOEzVZ': ('사진 위 안내문', 'DSqv3LOEzVZ', '현장 사진 위에 안내문 이미지를 배치한 표지'),
        'cltoo-DS8dkRTE0xK': ('아홉 사진 체크', 'DS8dkRTE0xK', '아홉 칸 이미지와 선택 표시를 묶은 표지'),
        'cltoo-DgXB42IGmQ1': ('사진 위 말풍선', 'DgXB42IGmQ1', '사진 위 작은 말풍선과 하단 제목을 결합한 표지'),
        'cltoo-Cqusl0rSLR8': ('세 장 가로 연결', 'Cqusl0rSLR8', '세 개의 사진을 가로로 두고 아래에 정보를 담은 표지'),
    }
    refs = {
        key: {'author': '클투', 'title': title,
              'url': 'https://www.instagram.com/p/' + shortcode + '/',
              'note': note, 'new': True}
        for key, (title, shortcode, note) in refs.items()
    }
    recipes = {
        'B52': '사진 하단의 라벨과 두 줄을 가운데 맞추고 둘째 줄을 초록으로 강조한다.',
        'B53': '사람과 반려견이 아래에 있는 사진을 고르고 위 왼쪽에 제목을 둔다.',
        'B54': '사진 아래 왼쪽에 작은 제호와 흰 제목을 정렬한다.',
        'B55': '사진 중앙의 원형 배지를 글자와 함께 바꾸고 아래에 두 줄을 맞춘다.',
        'B56': '포스터 사진과 후기 질문을 조합해 참여자의 답을 기다린다.',
        'B57': '현장 사진과 실제 안내문을 각각 바꾸고 아래에 확인할 내용을 적는다.',
        'B58': '아홉 사진과 항목 이름을 바꾸어 준비물이나 확인 목록을 만든다.',
        'B59': '사진 속 빈 공간에 말풍선 세 개를 옮겨 짧은 말을 붙인다.',
        'B60': '세 사진에 다른 장면을 넣고 아래에 제목과 장소, 날짜를 정리한다.',
    }
    return refs, recipes
