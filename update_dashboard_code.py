# -*- coding: utf-8 -*-
"""
Script to upgrade engstudy.html and index.html:
1. YouTube IFrame Player API based continuous auto-play engine with multi-layer fallback.
2. Full mobile responsive card-feed styling and enlarged example visibility.
"""

import re

NEW_MOBILE_CSS = """
        /* ==========================================================================
           Mobile & Tablet Responsive System (Smart Card Feed & High-Legibility)
           ========================================================================== */
        @media (max-width: 1024px) {
            .table-wrapper {
                overflow-x: auto;
            }
            table {
                min-width: 900px;
            }
            .modal-body-grid {
                grid-template-columns: 1fr;
                overflow-y: auto;
            }
        }

        @media (max-width: 768px) {
            /* Mobile Header & Toolbar */
            header {
                padding: 14px 12px;
            }
            .header-inner {
                flex-direction: column;
                align-items: flex-start;
                gap: 12px;
            }
            .header-actions {
                width: 100%;
                justify-content: space-between;
            }
            .toolbar {
                padding: 12px 14px;
                gap: 10px;
            }
            .search-box {
                min-width: 100%;
            }
            .toolbar-actions {
                width: 100%;
                justify-content: space-between;
                margin-left: 0 !important;
            }
            .autoplay-start-btn {
                flex: 1;
                justify-content: center;
                padding: 10px 14px;
                font-size: 14px;
            }

            /* Transform Table to High-Legibility Mobile Card Feed */
            .table-wrapper {
                border: none !important;
                background: transparent !important;
                box-shadow: none !important;
                padding: 0 !important;
                overflow: visible !important;
            }
            table {
                min-width: 100% !important;
                width: 100% !important;
                border-collapse: separate;
                border-spacing: 0 16px;
            }
            thead {
                display: none !important;
            }
            tbody, tr, td {
                display: block !important;
                width: 100% !important;
            }
            tbody tr {
                background: var(--bg-card, #1E293B) !important;
                border: 1.5px solid var(--border, #334155) !important;
                border-radius: 16px !important;
                padding: 16px 18px !important;
                margin-bottom: 16px !important;
                box-shadow: 0 8px 20px -4px rgba(0, 0, 0, 0.4) !important;
                position: relative;
            }
            tbody tr:hover, tbody tr:active {
                border-color: var(--accent, #3B82F6) !important;
            }
            td {
                border: none !important;
                padding: 6px 0 !important;
                text-align: left !important;
            }

            .col-no {
                display: none !important;
            }
            .col-date {
                font-size: 12px !important;
                color: var(--text-muted, #94A3B8) !important;
                font-weight: 600;
                margin-bottom: 4px;
            }
            .col-title {
                font-size: 16.5px !important;
                font-weight: 800 !important;
                color: var(--text-primary, #F8FAFC) !important;
                line-height: 1.45 !important;
                margin-bottom: 12px !important;
                padding-bottom: 10px !important;
                border-bottom: 1px dashed var(--border, #334155) !important;
            }

            /* Key Expression Mobile Styling */
            .col-expr {
                background: rgba(16, 185, 129, 0.08) !important;
                border-left: 4px solid #10B981 !important;
                border-radius: 10px !important;
                padding: 12px 14px !important;
                margin-bottom: 10px !important;
                font-size: 15.5px !important;
                font-weight: 700 !important;
                color: #34D399 !important;
                line-height: 1.6 !important;
            }
            .col-expr::before {
                content: "🎯 핵심 영어 표현";
                font-size: 11px;
                font-weight: 800;
                display: block;
                color: #10B981;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 6px;
            }

            /* Meaning & Nuance Mobile Styling */
            .col-meaning {
                background: rgba(245, 158, 11, 0.06) !important;
                border-left: 4px solid #F59E0B !important;
                border-radius: 10px !important;
                padding: 10px 14px !important;
                margin-bottom: 10px !important;
                font-size: 14.5px !important;
                color: #FCD34D !important;
                line-height: 1.6 !important;
            }
            .col-meaning::before {
                content: "💡 뉘앙스 & 뜻";
                font-size: 11px;
                font-weight: 800;
                display: block;
                color: #F59E0B;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 4px;
            }

            /* Real Dialogue & Examples Mobile Styling - HIGH VISIBILITY */
            .col-exam {
                background: rgba(99, 102, 241, 0.12) !important;
                border-left: 4px solid #6366F1 !important;
                border-radius: 10px !important;
                padding: 14px 16px !important;
                margin-bottom: 12px !important;
                font-size: 15.5px !important;
                font-weight: 500 !important;
                color: #E0E7FF !important;
                line-height: 1.75 !important;
                white-space: pre-line !important;
                word-break: break-word !important;
            }
            .col-exam::before {
                content: "🗣️ 실전 회화 예문 (Real Dialogue)";
                font-size: 12px;
                font-weight: 800;
                display: block;
                color: #818CF8;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 6px;
            }

            /* Action Buttons in Mobile Card */
            .col-link {
                display: flex !important;
                gap: 8px !important;
                align-items: center !important;
                justify-content: space-between !important;
                padding-top: 10px !important;
                border-top: 1px solid rgba(255, 255, 255, 0.07) !important;
            }
            .col-link .play-btn {
                flex: 1 !important;
                padding: 11px 18px !important;
                font-size: 14px !important;
                border-radius: 10px !important;
                justify-content: center !important;
            }

            /* Mobile Modal Studio Window */
            .video-modal-backdrop {
                padding: 0 !important;
            }
            .video-modal-window {
                width: 100% !important;
                height: 100vh !important;
                max-height: 100vh !important;
                border-radius: 0 !important;
                border: none !important;
            }
            .modal-header {
                padding: 10px 14px !important;
                flex-wrap: wrap !important;
                gap: 8px !important;
            }
            .modal-header-left {
                width: 100%;
                justify-content: space-between;
                gap: 6px !important;
            }
            .modal-header-nav {
                width: 100%;
                justify-content: space-between;
                gap: 6px !important;
            }
            .modal-nav-btn {
                padding: 8px 12px !important;
                font-size: 12.5px !important;
                flex: 1;
                justify-content: center;
            }
            .modal-close-btn {
                width: 32px !important;
                height: 32px !important;
                font-size: 16px !important;
            }
            .modal-player-col {
                padding: 10px 12px !important;
                position: sticky !important;
                top: 0 !important;
                z-index: 20 !important;
                border-right: none !important;
                border-bottom: 2px solid var(--border, #374151) !important;
            }
            .modal-content-col {
                padding: 16px 14px 40px 14px !important;
                gap: 14px !important;
                background: var(--bg-primary, #0B0F19) !important;
            }
            .modal-video-title {
                font-size: 17px !important;
                line-height: 1.4 !important;
            }
            .study-card {
                padding: 14px 16px !important;
                border-radius: 12px !important;
            }
            .study-card-label {
                font-size: 12px !important;
            }
            .study-card-text {
                font-size: 15.5px !important;
                line-height: 1.7 !important;
            }
            .expr-text {
                font-size: 16.5px !important;
            }
            .exam-text {
                font-size: 16px !important;
                color: #E0E7FF !important;
            }
            .modal-actions-bar {
                gap: 8px !important;
            }
            .modal-tts-btn, .modal-ext-btn, .modal-copy-btn {
                padding: 9px 12px !important;
                font-size: 13px !important;
            }
        }

        /* Autoplay Toast Notification */
        .autoplay-toast {
            position: fixed;
            bottom: 24px;
            left: 50%;
            transform: translateX(-50%) translateY(100px);
            background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
            color: #F8FAFC;
            border: 1.5px solid #10B981;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.7), 0 0 20px rgba(16, 185, 129, 0.3);
            border-radius: 30px;
            padding: 12px 24px;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 14px;
            font-weight: 700;
            z-index: 99999;
            opacity: 0;
            transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
            pointer-events: none;
        }
        .autoplay-toast.show {
            transform: translateX(-50%) translateY(0);
            opacity: 1;
        }
"""

NEW_PLAYER_JS = """
        // ==========================================================================
        // Robust YouTube IFrame Player API & Continuous Autoplay Studio Engine
        // ==========================================================================
        let currentModalItem = null;
        let isAutoplay = true;
        let ytPlayer = null;
        let ytApiReady = false;
        let checkEndInterval = null;
        let isTransitioning = false;

        // 1. YouTube IFrame API Ready Handler
        window.onYouTubeIframeAPIReady = function() {
            ytApiReady = true;
            console.log('[YouTube API] IFrame Player API loaded and ready.');
        };
        if (window.YT && window.YT.Player) {
            ytApiReady = true;
        }

        function extractVideoId(url) {
            if (!url) return '';
            const m = url.match(/(?:v=|\/shorts\/|\.be\/)([a-zA-Z0-9_\-]{11})/);
            return m ? m[1] : '';
        }

        function openVideoModal(id) {
            const items = getFilteredData();
            const it = items.find(x => x.id === id) || (RAW_DATA[currentChannel] || []).find(x => x.id === id);
            if (!it || !it.link) return;

            currentModalItem = it;
            const vid = extractVideoId(it.link);

            // Populate Study Card Contents
            const isShort = isShorts(it);
            document.getElementById('modalBadge').className = isShort ? 'tag-shorts' : 'tag-full';
            document.getElementById('modalBadge').innerText = isShort ? '📱 쇼츠' : '🎬 본영상';
            document.getElementById('modalChannel').innerText = it.channel || currentChannel;
            document.getElementById('modalDate').innerText = it.date || '';
            document.getElementById('modalTitle').innerText = it.title || '';
            document.getElementById('modalExpr').innerText = it.expr || '(표현 없음)';
            document.getElementById('modalMeaning').innerText = it.meaning || it.expl || '(설명 없음)';
            document.getElementById('modalExam').innerText = it.exam || '(예문 없음)';
            document.getElementById('modalExternalLink').href = it.link;

            // Live Index Indicator (e.g. 1 / 120)
            const idx = items.findIndex(x => x.id === id);
            const ind = document.getElementById('modalIndexIndicator');
            if (ind) {
                ind.innerText = idx >= 0 ? `${idx + 1} / ${items.length}` : `${items.length}개`;
            }

            // Open Modal UI
            const modal = document.getElementById('videoModal');
            modal.classList.add('open');
            document.body.style.overflow = 'hidden';

            // Load Video in YouTube Player
            loadVideoInPlayer(vid);

            // Start Monitoring for Video End
            startPlaybackMonitoring();
        }

        function loadVideoInPlayer(vid) {
            isTransitioning = false;
            const container = document.querySelector('.modal-iframe-wrap');
            if (!container) return;

            // If YT.Player instance already exists and is active, load video directly
            if (ytPlayer && typeof ytPlayer.loadVideoById === 'function') {
                try {
                    ytPlayer.loadVideoById({
                        videoId: vid,
                        startSeconds: 0
                    });
                    if (typeof ytPlayer.playVideo === 'function') {
                        ytPlayer.playVideo();
                    }
                    return;
                } catch (e) {
                    console.warn('[YouTube Player] loadVideoById error, resetting player:', e);
                }
            }

            // Reset container with fresh iframe tag
            let originParam = '';
            if (window.location.origin && window.location.origin !== 'null' && !window.location.origin.startsWith('file:')) {
                originParam = `&origin=${encodeURIComponent(window.location.origin)}`;
            }

            container.innerHTML = `<iframe id="modalIframe" src="https://www.youtube.com/embed/${vid}?autoplay=1&rel=0&enablejsapi=1&playsinline=1${originParam}" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>`;

            // If YT API is ready, bind YT.Player to the iframe
            if (window.YT && window.YT.Player) {
                try {
                    ytPlayer = new YT.Player('modalIframe', {
                        events: {
                            'onReady': function(e) {
                                try { e.target.playVideo(); } catch (err) {}
                            },
                            'onStateChange': function(e) {
                                handlePlayerStateChange(e.data);
                            },
                            'onError': function(err) {
                                console.warn('[YouTube Player Error]', err);
                                if (isAutoplay && !isTransitioning) {
                                    setTimeout(playNextModalVideo, 2500);
                                }
                            }
                        }
                    });
                } catch (err) {
                    console.warn('[YouTube API] YT.Player init error:', err);
                }
            }
        }

        function handlePlayerStateChange(state) {
            // YT.PlayerState.ENDED = 0
            if (state === 0 && isAutoplay && !isTransitioning) {
                isTransitioning = true;
                showAutoplayToast('영상 종료 ▶ 다음 영상으로 자동 이동합니다');
                setTimeout(() => {
                    playNextModalVideo();
                    isTransitioning = false;
                }, 750);
            }
        }

        function startPlaybackMonitoring() {
            if (checkEndInterval) clearInterval(checkEndInterval);
            checkEndInterval = setInterval(() => {
                if (!isAutoplay || !currentModalItem || isTransitioning) return;

                // 1. YouTube Player API state & time check
                if (ytPlayer && typeof ytPlayer.getPlayerState === 'function') {
                    try {
                        const state = ytPlayer.getPlayerState();
                        const cur = ytPlayer.getCurrentTime ? ytPlayer.getCurrentTime() : 0;
                        const dur = ytPlayer.getDuration ? ytPlayer.getDuration() : 0;

                        if (state === 0 || (dur > 2 && cur >= dur - 0.4)) {
                            handlePlayerStateChange(0);
                            return;
                        }
                    } catch (e) {}
                }

                // 2. PostMessage heartbeat to keep iframe event stream active
                const iframe = document.getElementById('modalIframe');
                if (iframe && iframe.contentWindow) {
                    try {
                        iframe.contentWindow.postMessage(JSON.stringify({
                            event: 'listening',
                            id: 1
                        }), '*');
                        iframe.contentWindow.postMessage(JSON.stringify({
                            event: 'command',
                            func: 'addEventListener',
                            args: ['onStateChange']
                        }), '*');
                    } catch (e) {}
                }
            }, 800);
        }

        function showAutoplayToast(msg) {
            let toast = document.getElementById('autoplayToast');
            if (!toast) {
                toast = document.createElement('div');
                toast.id = 'autoplayToast';
                toast.className = 'autoplay-toast';
                document.body.appendChild(toast);
            }
            toast.innerHTML = `<span>⚡</span> <span>${msg}</span>`;
            toast.classList.add('show');
            setTimeout(() => {
                toast.classList.remove('show');
            }, 2500);
        }

        function startContinuousPlay() {
            const items = getFilteredData();
            if (items.length > 0) {
                isAutoplay = true;
                updateAutoplayUI();
                showAutoplayToast('연속 자동재생이 시작되었습니다!');
                openVideoModal(items[0].id);
            } else {
                alert('재생할 영상이 없습니다.');
            }
        }

        function playNextModalVideo() {
            if (!currentModalItem) return;
            const items = getFilteredData();
            const curIdx = items.findIndex(x => x.id === currentModalItem.id);
            if (curIdx >= 0 && curIdx < items.length - 1) {
                openVideoModal(items[curIdx + 1].id);
            } else if (items.length > 0) {
                // Loop back to start
                openVideoModal(items[0].id);
            }
        }

        function playPrevModalVideo() {
            if (!currentModalItem) return;
            const items = getFilteredData();
            const curIdx = items.findIndex(x => x.id === currentModalItem.id);
            if (curIdx > 0) {
                openVideoModal(items[curIdx - 1].id);
            } else if (items.length > 0) {
                openVideoModal(items[items.length - 1].id);
            }
        }

        function toggleAutoplay() {
            isAutoplay = !isAutoplay;
            updateAutoplayUI();
            showAutoplayToast(isAutoplay ? '연속 자동재생 ON' : '연속 자동재생 OFF');
        }

        function updateAutoplayUI() {
            const btn = document.getElementById('modalAutoplayBtn');
            const dot = document.getElementById('autoplayStatusDot');
            const txt = document.getElementById('autoplayStatusText');
            if (btn && dot && txt) {
                if (isAutoplay) {
                    btn.classList.remove('disabled');
                    dot.classList.remove('inactive');
                    txt.innerText = '연속재생 ON';
                } else {
                    btn.classList.add('disabled');
                    dot.classList.add('inactive');
                    txt.innerText = '연속재생 OFF';
                }
            }
        }

        function closeVideoModal() {
            const modal = document.getElementById('videoModal');
            modal.classList.remove('open');
            if (checkEndInterval) {
                clearInterval(checkEndInterval);
                checkEndInterval = null;
            }
            if (ytPlayer && typeof ytPlayer.stopVideo === 'function') {
                try { ytPlayer.stopVideo(); } catch (e) {}
            }
            const container = document.querySelector('.modal-iframe-wrap');
            if (container) {
                container.innerHTML = '<iframe id="modalIframe" src="" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>';
            }
            ytPlayer = null;
            document.body.style.overflow = '';
            currentModalItem = null;
            if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();
            }
        }

        function handleModalBackdropClick(e) {
            if (e.target.id === 'videoModal') {
                closeVideoModal();
            }
        }

        function copyCurrentModalExpr() {
            if (currentModalItem && currentModalItem.expr) {
                copyText(currentModalItem.expr);
            }
        }

        // Web Speech API Native Pronunciation TTS
        function speakEnglish(rawText) {
            if (!('speechSynthesis' in window)) {
                alert('이 브라우저는 음성 재생을 지원하지 않습니다.');
                return;
            }
            window.speechSynthesis.cancel();
            const engMatches = rawText.match(/[a-zA-Z\s',~!?\.\-]{3,}/g);
            const text = engMatches ? engMatches.join('. ') : rawText.replace(/[•\-\n\r]/g, ' ').trim();
            const utter = new SpeechSynthesisUtterance(text);
            utter.lang = 'en-US';
            utter.rate = 0.92;
            window.speechSynthesis.speak(utter);
        }

        function speakText(id) {
            const items = RAW_DATA[currentChannel] || [];
            const it = items.find(x => x.id === id);
            if (!it) return;
            const toSpeak = (it.expr || '') + ' ' + (it.exam || '');
            speakEnglish(toSpeak);
        }

        function speakCurrentModal() {
            if (!currentModalItem) return;
            const toSpeak = (currentModalItem.expr || '') + ' ' + (currentModalItem.exam || '');
            speakEnglish(toSpeak);
        }

        // Keyboard Shortcuts
        window.addEventListener('keydown', (e) => {
            const modal = document.getElementById('videoModal');
            if (modal && modal.classList.contains('open')) {
                if (e.key === 'Escape') {
                    closeVideoModal();
                } else if (e.key === 'ArrowRight') {
                    e.preventDefault();
                    playNextModalVideo();
                } else if (e.key === 'ArrowLeft') {
                    e.preventDefault();
                    playPrevModalVideo();
                }
            }
        });

        // YouTube IFrame PostMessage Hook for Auto-Advancing when video ends
        window.addEventListener('message', (event) => {
            try {
                const data = typeof event.data === 'string' ? JSON.parse(event.data) : event.data;
                if (data && isAutoplay) {
                    // YouTube state 0 = ENDED
                    if (data.info === 0 || (data.event === 'onStateChange' && data.info === 0)) {
                        handlePlayerStateChange(0);
                    }
                }
            } catch (err) {}
        });
"""

def upgrade_file(file_path):
    print(f"Upgrading {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Ensure YouTube IFrame API script tag is in <head>
    if 'https://www.youtube.com/iframe_api' not in html:
        html = html.replace('</head>', '    <script src="https://www.youtube.com/iframe_api"></script>\n</head>')

    # 2. Inject Mobile Responsive CSS before </style>
    if '/* Mobile & Tablet Responsive System (Smart Card Feed & High-Legibility) */' not in html:
        # Replace old media query
        old_media = """        /* Responsive */
        @media (max-width: 1024px) {
            .table-wrapper {
                overflow-x: auto;
            }
            table {
                min-width: 900px;
            }
        }"""
        if old_media in html:
            html = html.replace(old_media, NEW_MOBILE_CSS)
        else:
            html = html.replace('</style>', NEW_MOBILE_CSS + '\n    </style>')

    # 3. Replace Player JS Engine
    js_start_marker = "// ==========================================================================\n        // Modal & Continuous Autoplay Studio Engine\n        // =========================================================================="
    js_end_marker = "        // Smart Channel Switching: auto-selects tab with available data"

    p1 = html.find(js_start_marker)
    p2 = html.find(js_end_marker)

    if p1 != -1 and p2 != -1:
        html = html[:p1] + NEW_PLAYER_JS.strip() + "\n\n        " + html[p2:]
        print("  ✓ Upgraded YouTube Player Engine successfully.")
    else:
        print("  ⚠️ Warning: Could not locate JS markers.")

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  ✓ Saved {file_path}")

if __name__ == '__main__':
    upgrade_file('영어/engstudy.html')
    upgrade_file('영어/index.html')
