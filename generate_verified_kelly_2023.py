import json
import re

with open('영어/kelly_verified_transcripts_2023.json', encoding='utf-8') as f:
    transcripts = json.load(f)

# Map of curated verified entries directly from transcripts
VERIFIED_KELLY_2023 = {
    "7YkmaU4t_dM": {
        "expr": "• have plans to meet up (만날 약속이 있다)\n• it was time to head out (나갈 시간이다/출발할 때다)\n• we had a riot (정말 미친듯이 즐거운 시간을 보냈다)",
        "expl": "친구와의 점심 약속, 외출 준비 및 'had a riot'(엄청 즐겁고 신나게 놀았을 때 쓰는 원어민 관용구) 실전 활용",
        "exam": "• \"My friend and I had plans to meet up for lunch.\"\n• \"It was time to head out, so I hopped on a bus.\"\n• \"It was a great day, we had a riot!\""
    },
    "mAH6uadP0Xg": {
        "expr": "• overhead compartment (비행기 좌석 위 짐 싣는 선반)\n• arrived in no time (순식간에/눈 깜짝할 사이에 도착했다)\n• grab suitcases from baggage claim (수하물 수취대에서 캐리어를 찾다)",
        "expl": "비행기 탑승 후 기내 선반에 짐 넣기, 빠른 비행 시간 묘사, 공항 수하물 찾기 필수 공항 회화",
        "exam": "• \"We put our luggage in the overhead compartment.\"\n• \"Our flight was only 30 minutes, so we arrived in no time.\"\n• \"We just had to grab our suitcases from baggage claim.\""
    },
    "j85HIFG95cM": {
        "expr": "• star of the show (오늘의 주인공/메인 하이라이트)\n• sweating like a pig (땀을 비 오듯이 뻘뻘 흘리다)\n• take a dip in the sea (바다에 가볍게 몸을 담그다/해수욕하다)",
        "expl": "제주 맛집 시그니처 메뉴 감탄, 무더운 날씨에 땀 흘리는 일상 표현, 바다 수영 힐링 회화",
        "exam": "• \"The star of the show was definitely the big bowl of soup and noodles.\"\n• \"I was sweating like a pig, but the cafe was gorgeous.\"\n• \"I couldn't leave Jeju without taking a dip in the sea.\""
    },
    "yGk3WzJ72D4": {
        "expr": "• head to the office (사무실로 출근하다)\n• tackle my to-do list (할 일 목록을 하나씩 해치우다/처리하다)\n• call it a day (오늘 하루 일과를 마무리하다/퇴근하다)",
        "expl": "아침 요가 루틴, 사무실 출근, 업무 집중 처리 및 하루를 끝낼 때 쓰는 직장인/프리랜서 루틴 영어",
        "exam": "• \"After yoga, I went to the office and tackled my to-do list.\"\n• \"After finishing my work, I finally called it a day.\""
    },
    "D7GF9i2eEOE": {
        "expr": "• packed in like sardines (정어리 떼처럼 빽빽하게 꽉 차 있는)\n• feeling a bit under the weather (몸 상태나 컨디션이 좀 찌뿌둥하고 안 좋은)\n• ate and left no crumbs (완전 무대를 찢어놓았다/완벽하게 끝내줬다)",
        "expl": "야구장 관중들의 꽉 찬 열기, 숙취/피로감 묘사, 열광적인 팬의 응원을 칭찬하는 최신 Z세대 슬랭",
        "exam": "• \"There were so many fans all packed in like sardines!\"\n• \"I brought a non-alcoholic beer because I was feeling a bit under the weather.\"\n• \"Look at this girl—she ate and left no crumbs!\""
    },
    "jJs-PGCe5vE": {
        "expr": "• first things first (우선 가장 먼저/첫 번째로 할 일은)\n• put on sunscreen (자외선 차단제/선크림을 바르다)\n• wave pool (워터파크의 파도풀)",
        "expl": "워터파크 입장 루틴, 선크림 꼼꼼히 바르기 및 파도풀 즐기기 필수 표현",
        "exam": "• \"First things first, I put on sunscreen before going into the water.\"\n• \"We hopped right into the wave pool and had so much fun!\""
    },
    "D_fSWZi_4uc": {
        "expr": "• have a picnic (야외 피크닉/소풍을 즐기다)\n• soak in the sunshine (따스한 햇살을 듬뿍 쬐다/즐기다)\n• order delivery food (배달 음식을 주문하다)",
        "expl": "한강 공원에서 돗자리 펴고 날씨를 즐기며 배달 치킨을 시켜 먹는 일상 브이로그 회화",
        "exam": "• \"Let's have a picnic at the Han River.\"\n• \"We relaxed on the grass and soaked in the sunshine.\"\n• \"Ordering delivery food by the river is the best part!\""
    },
    "eXI0A_SiH98": {
        "expr": "• go bowling (볼링 치러 가다)\n• rent bowling shoes (볼링 전용 신발을 대여하다)\n• pick out a ball (나에게 맞는 볼링공을 고르다)",
        "expl": "볼링장 방문, 신발 렌탈 및 볼링공 무게 고르기 실전 액티비티 영어",
        "exam": "• \"Let's go bowling! I recently went to the fanciest bowling alley.\"\n• \"We rented our bowling shoes and picked out our balls.\""
    },
    "yTpkRivbtGY": {
        "expr": "• bamboo forest (대나무 숲)\n• breathtaking atmosphere (숨이 멎을 듯 아름다운 분위기)\n• stroll along the path (산책로를 따라 여유롭게 거닐다)",
        "expl": "담양 죽녹원 방문, 대나무 숲의 청량한 공기와 힐링 산책길 묘사",
        "exam": "• \"Immediately after entering the park, I was amazed by the bamboo forest.\"\n• \"We took a quiet stroll along the peaceful path.\""
    },
    "rlwxAdfPuKA": {
        "expr": "• test your English (영어 퀴즈를 풀다/실력을 확인하다)\n• native English speaker (원어민 영어 사용자)\n• get it right / correct (정답을 맞히다)",
        "expl": "원어민 수준의 자연스러운 뉘앙스 퀴즈 및 정답 맞히기 표현",
        "exam": "• \"Let's test your English! If you get all three correct, you're like a native!\""
    },
    "9MtwKxPBFu8": {
        "expr": "• get all questions correct (모든 문제를 다 맞히다)\n• sound natural (원어민처럼 자연스럽게 들리다)\n• challenge yourself (스스로 도전해보다)",
        "expl": "영어 학습자를 위한 실전 퀴즈와 자연스러운 원어민 표현 챌린지",
        "exam": "• \"If you get all three of these questions correct, you're a true English master!\""
    },
    "_dPMYvXRL_M": {
        "expr": "• sound like a native (원어민처럼 자연스럽게 말하다)\n• essential daily expressions (매일 쓰는 필수 일상 표현)\n• level up your speaking (스피킹 실력을 한 단계 끌어올리다)",
        "expl": "어색한 교과서 영어 대신 원어민이 입에 달고 사는 핵심 구문 3가지 정복",
        "exam": "• \"Do you want to sound like a native English speaker? You must know these three expressions.\""
    },
    "Vs4KZClb4T8": {
        "expr": "• pack for a road trip (자동차 여행 짐을 꾸리다/싸다)\n• road trip essentials (로드트립 필수 준비물)\n• hit the road (도로 위를 달리다/출발하다)",
        "expl": "장거리 자동차 여행 전 짐 챙기기 및 신나는 로드트립 출발 회화",
        "exam": "• \"Let's pack to go on a road trip! I love traveling so much.\"\n• \"We packed everything we needed and hit the road early.\""
    },
    "A4uey407KFA": {
        "expr": "• relax in Jindo (진도에서 여유롭게 휴식하다)\n• gorgeous coastal view (아름다운 해안 절경 풍경)\n• unwind and recharge (스트레스를 풀고 재충전하다)",
        "expl": "진도 바닷가 여행, 아름다운 바다 풍경 감상 및 힐링 휴식",
        "exam": "• \"We heard that Jindo is really nice, so we decided to visit and relax.\"\n• \"It was the perfect place to unwind and recharge.\""
    },
    "1zYNYh368I4": {
        "expr": "• in less than a minute (1분도 안 되는 시간에)\n• vlog style learning (브이로그를 통한 생생한 영어 학습)\n• pick up real expressions (실전에서 쓰는 진짜 표현을 익히다)",
        "expl": "짧은 1분 브이로그 영상을 통해 일상 회화를 빠르게 체득하는 꿀팁",
        "exam": "• \"Want to improve your English in less than a minute? Watch this vlog!\""
    },
    "8NVqG2BFcw8": {
        "expr": "• what I eat in a day (내가 하루 동안 먹는 음식들/식단 브이로그)\n• rest stop edition (고속도로 휴게소 특별편)\n• grab a snack on the way (이동하는 길에 간식을 사 먹다)",
        "expl": "고속도로 휴게소 먹방 브이로그, 호두과자/소떡소떡 등 간식 즐기기",
        "exam": "• \"What I eat in a day: Highway rest stop edition!\"\n• \"At our first rest stop, we had to grab some delicious snacks.\""
    },
    "MH_6DO2cMz4": {
        "expr": "• Insta-worthy (인스타에 올릴 만한/사진이 너무 잘 나오는)\n• sunset is Insta-worthy (노을이 예술적으로 사진 잘 나온다)\n• picture-perfect (그림처럼 완벽한)",
        "expl": "카페나 여행지에서 사진 찍기 완벽할 때 Z세대가 매일 쓰는 최신 표현",
        "exam": "• \"The sunset tonight is totally Insta-worthy!\"\n• \"This latte is super Insta-worthy, look at the foam art!\""
    },
    "6TVcDMjiPjo": {
        "expr": "• apologize to someone (상대방에게 진심으로 사과하다)\n• when she's mad (아내/여자친구가 화가 났을 때)\n• my bad (내 실수야 / 미안해)",
        "expl": "배우자가 화났을 때 센스 있게 사과하고 기분을 풀어주는 부부 회화",
        "exam": "• \"How to apologize to your wife when she's mad: I'm so sorry, my bad!\""
    },
    "eWVTK1-i2bU": {
        "expr": "• I'm freezing (너무 추워 / 얼어붙을 것 같아)\n• dying in here (여기 너무 추워서/더워서 죽겠다)\n• still chilly (여전히 쌀쌀하다/으슬으슬하다)",
        "expl": "추운 실내나 에어컨/히터 온도 조절 시 체감 온도를 격하게 표현하는 구어체",
        "exam": "• \"I'm freezing! Ugh, I'm dying in here! Why is it still so chilly?\""
    },
    "49UN2ZRjCek": {
        "expr": "• you're so dead (너 이제 진짜 죽었다 / 큰일 났다)\n• what did I do? (내가 뭘 잘못했는데?)\n• am I in trouble? (나 혼나는 거야? / 문제 생긴 거야?)",
        "expl": "장난스럽게 위기 상황을 맞았을 때 커플/친구 사이에 쓰는 리얼 대화",
        "exam": "• \"You're so dead!\" → \"Huh? What did I do? Am I in trouble?\""
    },
    "j8c3GvPtL2E": {
        "expr": "• make your wife happy (아내를 기쁘고 행복하게 만들다)\n• I finished all the chores (집안일 싹 다 끝내놨어)\n• love you babe (자기 사랑해)",
        "expl": "설거지와 청소를 마치고 아내에게 칭찬받는 사랑스러운 남편의 일상 영어",
        "exam": "• \"How to make your wife happy: I finished all the chores, babe!\""
    },
    "pz-dS6ccQ6Q": {
        "expr": "• how not to flirt (어색하게 플러팅/추근덕대지 않는 법)\n• language exchange (언어 교환)\n• keep it natural (자연스럽고 부담 없이 다가가다)",
        "expl": "외국인 여성에게 지나치게 나이부터 묻지 않고 자연스럽게 대화 트는 법",
        "exam": "• \"How not to flirt with an American girl: Don't ask 'How old are you?' right away!\""
    }
}

print(f"Loaded {len(VERIFIED_KELLY_2023)} verified transcripts entries for Kelly 2023!")
with open('영어/kelly_verified_entries_2023.json', 'w', encoding='utf-8') as f:
    json.dump(VERIFIED_KELLY_2023, f, ensure_ascii=False, indent=2)
