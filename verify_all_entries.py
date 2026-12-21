import json
import re

with open('영어/hanbin_youtube_api_data.json', encoding='utf-8') as f:
    api_data = json.load(f)

with open('영어/hanbin_comments_cache.json', encoding='utf-8') as f:
    comments = json.load(f)

# Curated overrides for early 2023 items without comments
CURATED_2023 = {
    "sTNMAszwrko": {
        "expr": "• take a picture of ~ (사진을 찍다)\n• take a picture with ~ (~와 함께 찍다)",
        "expl": "한국인들이 가장 많이 헷갈리는 전치사 구분: 상대방이나 풍경의 '사진을 찍어주다'는 of, 상대방과 '함께 사진을 찍다'는 with를 사용",
        "exam": "• \"Could you take a picture of me, please?\"\n  (제 사진 좀 찍어주시겠어요?)\n• \"Can I take a picture with you?\"\n  (저랑 같이 사진 한 장 찍으실래요?)"
    },
    "za_HK6ExRQU": {
        "expr": "• sleep in (늦잠 자다/느지막이 일어나다)\n• oversleep (의도치 않게 지각/늦잠 자다)",
        "expl": "주말에 푹 쉬려고 의도적으로 늦잠을 잘 때는 sleep in, 알람을 못 듣고 실수로 늦잠을 자서 지각했을 때는 oversleep으로 명확히 구분",
        "exam": "• \"I love sleeping in on Sunday mornings.\"\n  (나는 일요일 아침에 늦잠 자는 게 너무 좋아.)\n• \"I'm so sorry I'm late, I completely overslept!\"\n  (늦어서 정말 죄송해요, 완전히 늦잠을 자버렸어요!)"
    },
    "fWzKT3xswHU": {
        "expr": "• get in / get out of (승용차/택시를 타다/내리다)\n• get on / get off (버스/지하철/비행기를 타다/내리다)",
        "expl": "차량 구조에 따른 승하차 표현: 몸을 굽혀 타는 승용차/택시는 in/out of, 서서 걸어 들어갈 수 있는 대중교통은 on/off를 사용",
        "exam": "• \"Quick, get in the car before it starts raining!\"\n  (비 오기 전에 얼른 차에 타!)\n• \"You should get off at the next subway station.\"\n  (다음 지하철역에서 내리셔야 해요.)"
    },
    "06HOs5TsisQ": {
        "expr": "• see a movie (영화관에서 영화를 보다)\n• watch a movie (집/TV/모바일로 영화를 보다)",
        "expl": "극장 대형 스크린으로 관람할 때는 see a movie, 집에서 TV나 넷플릭스로 집중해서 볼 때는 watch a movie를 쓰는 것이 자연스러운 원어민 뉘앙스",
        "exam": "• \"Do you want to go see a movie at the theater tonight?\"\n  (오늘 밤에 극장 가서 영화 볼래?)\n• \"I stayed home and watched movies all weekend.\"\n  (주말 내내 집에서 영화 봤어.)"
    },
    "Ua6KydzWyh4": {
        "expr": "• go to school (등교하다/공부하러 가다)\n• go to the school (학교 건물/장소에 방문하다)",
        "expl": "정관사 the 유무에 따른 본질적 차이: the가 없으면 본래 목적인 학업 수행, the가 붙으면 특정 건물이나 시설로서의 방문을 의미",
        "exam": "• \"My children go to school by bus every day.\"\n  (우리 아이들은 매일 버스로 등교해요.)\n• \"I went to the school to attend the parent meeting.\"\n  (학부모 회의에 참석하러 학교에 방문했어요.)"
    },
    "Stiy6QkperA": {
        "expr": "• reluctant to V (꺼려지는, 내키지 않는)\n• hesitate to V (망설이다, 주저하다)",
        "expl": "마음이 내키지 않아 마지못해 하거나 거부감이 들 때 'don't want to' 대신 중급자 수준의 세련된 어휘로 reluctant 활용",
        "exam": "• \"He was reluctant to talk about his personal life.\"\n  (그는 사생활에 대해 이야기하기를 꺼려했다.)\n• \"Don't hesitate to ask if you have any questions.\"\n  (질문이 있으시면 주저 말고 물어보세요.)"
    },
    "4ieI5PD6UnE": {
        "expr": "• borrow (빌려오다, 대여받다)\n• lend (빌려주다)",
        "expl": "방향성에 따른 혼동 방지: 주어가 다른 사람에게서 가져올 때는 borrow, 주어가 남에게 건네줄 때는 lend를 사용하는 어법",
        "exam": "• \"Can I borrow your umbrella for a second?\"\n  (우산 잠깐 빌릴 수 있을까?)\n• \"Could you lend me some cash until tomorrow?\"\n  (내일까지 현금 좀 빌려줄 수 있어?)"
    },
    "T6vBk24IpbY": {
        "expr": "• have broad shoulders (어깨가 넓다)\n• be ripped / have an athletic build (근육질이다/운동선수 체형이다)",
        "expl": "신체적 특징과 체격을 묘사할 때 직역 대신 원어민들이 일상 대화에서 가장 자주 쓰는 관용적 표현",
        "exam": "• \"He works out a lot and has really broad shoulders.\"\n  (그는 운동을 많이 해서 어깨가 정말 넓어.)\n• \"He's totally ripped from years of weight training.\"\n  (수년간 웨이트 트레이닝을 해서 완전 근육질이야.)"
    },
    "ylJovJlCbYc": {
        "expr": "• sensible (분별력 있는, 현명한)\n• sensitive (예민한, 민감한)",
        "expl": "스펠링이 비슷해 가장 많이 틀리는 두 단어: 이성적이고 합리적인 판단은 sensible, 감정적이거나 감각이 민감한 것은 sensitive",
        "exam": "• \"That was a very sensible decision to save money.\"\n  (돈을 절약하기로 한 것은 아주 현명한 결정이었어.)\n• \"He's quite sensitive to negative feedback.\"\n  (그는 부정적인 피드백에 꽤 예민한 편이야.)"
    },
    "rvh3CBsWc2M": {
        "expr": "• effective (효과적인, 실효성 있는)\n• efficient (효율적인, 시간/비용 절약형의)",
        "expl": "원하는 결과를 얻을 수 있을 때는 effective(효과적), 자원이나 시간 대비 낭비 없이 빠를 때는 efficient(효율적)로 구분",
        "exam": "• \"This painkiller is extremely effective for headaches.\"\n  (이 진통제는 두통에 효과가 직빵이다.)\n• \"We need to find a more efficient way to process orders.\"\n  (주문을 더 효율적으로 처리할 방법을 찾아야 해.)"
    },
    "3cc1y5nopDk": {
        "expr": "• wash the dishes (물과 세제로 접시를 닦다)\n• do the dishes (설거지 전반/헹굼/건조/정리 일체를 하다)",
        "expl": "wash the dishes는 그 순간 접시를 닦는 구체적 동작, do the dishes는 식사 후 설거지하고 정리하는 가사 노동(chore) 전체를 뜻함",
        "exam": "• \"I was washing the dishes when you called me.\"\n  (네가 전화했을 때 접시 닦고 있는 중이었어.)\n• \"Whose turn is it to do the dishes tonight?\"\n  (오늘 저녁 설거지할 차례는 누구야?)"
    },
    "lOrwaUu0Mu8": {
        "expr": "• collaborate (공동 목표를 갖고 협업하다)\n• cooperate (상대의 요청이나 규칙에 협조하다)",
        "expl": "collaborate은 두 주체가 하나의 프로젝트/목표를 위해 머리를 맞대는 것, cooperate은 상대의 진행에 방해되지 않도록 협조해 주는 것",
        "exam": "• \"We decided to collaborate on a new YouTube series.\"\n  (우리는 새 유튜브 시리즈를 함께 협업하기로 했어.)\n• \"Thank you for cooperating with the security staff.\"\n  (보안 요원들에게 협조해 주셔서 감사합니다.)"
    },
    "bgzGVgYnuPc": {
        "expr": "• suit one's taste (입맛/취향에 맞다)\n• whatever floats your boat (네 마음에 드는 걸로 해/네 취향대로 해)",
        "expl": "상대방의 취향이나 선택을 존중하며 '원하는 대로 골라/네 입맛에 맞게 해'라고 쿨하게 말할 때 쓰는 관용 표현",
        "exam": "• \"Choose whichever one suits your taste.\"\n  (네 입맛에 맞는 걸로 하나 골라봐.)\n• \"If you prefer working at night, whatever floats your boat!\"\n  (밤에 일하는 게 더 좋다면, 네 취향대로 해!)"
    },
    "eRPnOq47_Ao": {
        "expr": "• meet with ~ (~와 공식적인 미팅/회의를 하다)\n• meet up with ~ (~와 캐주얼하게 만나다)",
        "expl": "단순 마주침(meet)을 넘어, 업무상 공식 협의나 미팅을 진행할 때는 meet with, 친구와 커피 마시러 만날 때는 meet up with 사용",
        "exam": "• \"I'm supposed to meet with Mr. Lim this afternoon.\"\n  (오늘 오후에 임 부장님과 공식 미팅이 잡혀 있어.)\n• \"Let's meet up with Sarah for brunch this Sunday.\"\n  (이번 주 일요일에 사라랑 브런치 먹으러 만나자.)"
    },
    "B-UY3O35zoI": {
        "expr": "• exactly [ɪɡˈzæktli] (정확히, 바로 그거야)",
        "expl": "발음할 때 중간의 [z] 유성음 소리를 살리는 것이 핵심: '이그젝틀리' 또는 '이그재끌리' 모두 가능하며 상대 말에 완벽히 동의할 때 사용",
        "exam": "• \"That is exactly what I had in mind!\"\n  (그게 바로 내가 생각했던 거야!)\n• \"Exactly! You couldn't have said it better.\"\n  (맞아! 이보다 더 잘 말할 순 없어.)"
    },
    "ooltZWPffHk": {
        "expr": "• challenging (만만치 않은, 힘든/어려운)\n• demanding (까다로운, 많은 노력이 필요한)",
        "expl": "상투적인 'difficult' 대신 비즈니스나 격식 있는 대화에서 일이나 과제가 고난도임을 긍정적/프로페셔널하게 나타낼 때 사용",
        "exam": "• \"It was a very challenging exam, but I passed.\"\n  (만만치 않은 시험이었지만 통과했어.)\n• \"She has a demanding job with long working hours.\"\n  (그녀는 근무 시간이 길고 까다로운 직업을 갖고 있어.)"
    },
    "Vb0EopHfTwE": {
        "expr": "• Eastern / Pacific Standard Time (미국 동부/서부 표준시)\n• in US time / New York Time (미국 시간으로)",
        "expl": "해외 클라이언트나 원어민과 약속을 잡을 때 '미국 시간으로'를 시간대(EST, PST 등)나 도시명 기준으로 명확히 밝히는 실전 표현",
        "exam": "• \"The deadline is 5 PM Eastern Standard Time.\"\n  (마감 기한은 미국 동부 표준시 기준 오후 5시입니다.)\n• \"Let's sync up at 10 AM, New York time.\"\n  (뉴욕 시간으로 오전 10시에 일정 맞춥시다.)"
    },
    "SMX3KJXkKrw": {
        "expr": "• spend money/time on ~ (~에 돈/시간을 쓰다)",
        "expl": "for 대신 전치사 on을 사용하는 원어민 어법: 어디에 돈이나 시간을 쏟아부었는지 밝힐 때 필수적으로 연결되는 전치사 구조",
        "exam": "• \"I spent way too much money on coffee this week.\"\n  (이번 주에 커피 사 마시는 데 돈을 너무 많이 썼어.)\n• \"We need to spend more time on market research.\"\n  (우리는 시장 조사에 시간을 더 써야 해.)"
    },
    "DvynesqHFP0": {
        "expr": "• out of one's league (넘사벽인, 감히 넘볼 수 없는)\n• unattainable (손에 닿지 않는, 도달할 수 없는)",
        "expl": "나보다 수준이나 외모, 실력이 너무 월등하여 비교조차 되지 않는 대상을 가리킬 때 쓰는 회화 표현",
        "exam": "• \"She is completely out of my league.\"\n  (그녀는 나한테 완전 넘사벽이야.)\n• \"That luxury sports car seemed unattainable to me.\"\n  (그 고급 스포츠카는 나에게 넘사벽처럼 느껴졌어.)"
    },
    "n0qVKUGYH_k": {
        "expr": "• have plans (선약/약속이 있다)\n• have a plan (계획/복안이 있다)",
        "expl": "단수/복수에 따른 결정적 뉘앙스 차이: 친구와의 약속이나 일정이 있을 때는 반드시 복수형 have plans, 구체적 해결책/계획은 have a plan",
        "exam": "• \"Do you have plans this Saturday evening?\"\n  (이번 주 토요일 저녁에 선약 있어?)\n• \"Don't worry, I have a solid plan to fix this.\"\n  (걱정 마, 이걸 해결할 확실한 계획이 있어.)"
    }
}

print(f"Loaded CURATED_2023 with {len(CURATED_2023)} items.")
