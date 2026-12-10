import html
import json
import math
from datetime import date
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="주원 DM Archive 💛", page_icon="💌", layout="centered")

st.markdown("""
<style>
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background: #ffffff !important;
    color: #222222;
}
[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #eeeeee;
}
.block-container {max-width: 760px; padding: 3.2rem 1.35rem 3rem !important; overflow: visible !important;}
/* Header spacing is deliberately generous to prevent glyphs being clipped */
[data-testid="stMarkdownContainer"], [data-testid="stMarkdown"] {overflow: visible !important;}
.archive-header {display:flex; align-items:center; gap:13px; padding: 15px 0 22px; min-height:104px; box-sizing:border-box; border-bottom:1px solid #eeeeee; overflow:visible !important;}
.archive-icon {display:flex; align-items:center; justify-content:center; width:50px; height:50px; flex-shrink:0; background:#f5f5f5; border-radius:50%; font-size:25px;}
.archive-heading {display:flex; flex-direction:column; justify-content:center; min-width:0; flex:1 1 auto; padding:8px 0 7px; box-sizing:border-box; overflow:visible !important;}
.archive-title {display:block; font-size:25px; font-weight:750; letter-spacing:-.65px; color:#222; line-height:1.55; padding:3px 0 5px; margin:0; overflow:visible !important;}
.archive-subtitle {display:block; font-size:13px; font-weight:500; letter-spacing:-.1px; color:#777; margin-top:2px; line-height:1.55; padding:1px 0 2px; overflow:visible !important;}
[data-testid="stChatMessage"] {background:transparent !important; border:none !important; padding:0 !important; gap:9px !important; align-items:flex-start; margin: 0 0 16px !important; width:100%; min-width:0;}
[data-testid="stChatMessageContent"] {min-width:0; max-width:100%; padding:0; flex:1 1 0;}
[data-testid="stChatMessageAvatarAssistant"], [data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarCustom"] {background:#f5f5f5 !important; color:#555 !important; border:0 !important; border-radius:50% !important; overflow:hidden !important; flex-shrink:0 !important; width:34px !important; height:34px !important;}
[data-testid="stChatMessageAvatarAssistant"] img, [data-testid="stChatMessageAvatarUser"] img, [data-testid="stChatMessageAvatarCustom"] img {width:100% !important; height:100% !important; object-fit:cover !important; border-radius:50% !important;}
[data-testid="stChatMessage"] [data-testid="stVerticalBlock"] {gap:5px;}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p {margin:0;}
.dm-row {display:flex; align-items:flex-end; gap:7px; width:100%; max-width:100%; min-width:0; box-sizing:border-box;}
.dm-bubble {background:#FFEDC6; color:#242424; font-size:15px; line-height:1.6; padding:10px 14px; border-radius:5px 17px 17px 17px; width:fit-content; max-width:min(78%, 440px); min-width:0; flex:0 1 auto; box-sizing:border-box; overflow-wrap:anywhere; word-break:normal; white-space:pre-wrap;}
.dm-time {color:#8b8b8b; font-size:11px; line-height:1.5; white-space:nowrap; padding-bottom:2px; flex:0 0 auto;}
.dm-media-time {font-size:11px; color:#8b8b8b; padding:0 0 3px;}
.dm-date {display:flex; align-items:center; justify-content:center; gap:12px; color:#888; font-size:12px; margin:22px 0 13px; white-space:nowrap;}
.dm-date::before,.dm-date::after {content:''; flex:1; height:1px; background:#eeeeee;}
.dm-empty {color:#888; font-size:13px; padding:8px 12px; border:1px solid #ededed; border-radius:12px; width:fit-content;}
[data-testid="stChatMessage"] img, [data-testid="stChatMessage"] video {border-radius:14px; max-width:100%;}
[data-testid="stChatMessage"] [data-testid="stVideo"] {max-width:360px;}
[data-testid="stChatMessage"] [data-testid="stImage"] {max-width:100%;}
@media(max-width:480px) {
    .block-container {padding-left:.85rem; padding-right:.85rem; padding-top:2.6rem !important;}
    .archive-header {min-height:96px; padding-top:13px; padding-bottom:19px;}
    .archive-title {font-size:23px; line-height:1.55;}
    .dm-bubble {max-width:calc(100% - 47px); font-size:14px; padding:9px 12px;}
    [data-testid="stChatMessage"] {margin-bottom:14px !important; gap:7px !important;}
}
</style>
<div class="archive-header"><div class="archive-icon">💌</div><div class="archive-heading"><div class="archive-title">주원 DM Archive 💛</div><div class="archive-subtitle">마이쭈워니💙</div></div></div>
""", unsafe_allow_html=True)

# Data is prepared locally and bundled with the application.
base = (Path(__file__).resolve().parent / "data").resolve()
chosen = base / "messages.json"
profile_path = Path(__file__).resolve().parent / "assets" / "juwon_profile.jpg"
profile_avatar = str(profile_path) if profile_path.is_file() else "💌"
st.sidebar.header("보관함")

@st.cache_data(show_spinner=False, max_entries=2)
def read_archive(path, modified, size):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))

try:
    stat = chosen.stat()
    archive = read_archive(str(chosen), stat.st_mtime_ns, stat.st_size)
    if archive.get("schemaVersion") != 1 or not isinstance(archive.get("messages"), list):
        raise ValueError("invalid archive")
    messages = [m for m in archive["messages"] if isinstance(m, dict) and isinstance(m.get("date"), str) and isinstance(m.get("parts"), list) and isinstance(m.get("timestamp"), (int, float)) and isinstance(m.get("id"), str)]
except (OSError, ValueError, TypeError, KeyError):
    st.info("표시할 보관함 데이터가 없어요.")
    st.stop()

def local_file(rel):
    if not isinstance(rel, str) or not rel:
        return None
    try:
        p = (base / rel).resolve()
        p.relative_to(base)
        return p if p.is_file() and p.stat().st_size > 0 else None
    except (OSError, ValueError, RuntimeError):
        return None

st.divider()

query = st.text_input("검색", placeholder="메시지 내용 검색", label_visibility="collapsed").strip().casefold()
kind = st.radio("메시지 종류", ["전체", "텍스트", "사진", "동영상"], horizontal=True, label_visibility="collapsed")
dates = sorted({m["date"][:10] for m in messages}, reverse=True)
selected = st.sidebar.selectbox("날짜", ["전체"] + dates)
page_size = st.sidebar.selectbox("페이지당 메시지", [20, 30, 50], index=1)
kind_map = {"텍스트": "text", "사진": "image", "동영상": "video"}

rows = [m for m in messages if (selected == "전체" or m["date"][:10] == selected)
        and (not query or any(query in str(p.get("text", "")).casefold() for p in m["parts"] if p.get("type") == "text"))
        and (kind == "전체" or any(p.get("type") == kind_map[kind] for p in m["parts"]))]
rows.sort(key=lambda m: (m["timestamp"], m["id"]))
if not rows:
    st.info("메시지가 없어요.")
    st.stop()

page_count = max(1, math.ceil(len(rows) / page_size))
signature = (str(chosen), query, kind, selected, page_size, page_count)
if st.session_state.get("dm_page_signature") != signature:
    st.session_state["dm_page_signature"] = signature
    st.session_state["dm_page"] = 1

def move_page(delta):
    st.session_state["dm_page"] = max(1, min(page_count, st.session_state["dm_page"] + delta))

if page_count > 1:
    prev_col, page_col, next_col = st.columns([1, 2, 1], vertical_alignment="center")
    with prev_col:
        st.button("‹ 이전", on_click=move_page, args=(-1,), disabled=st.session_state["dm_page"] == 1, use_container_width=True)
    with page_col:
        page = st.number_input("페이지", min_value=1, max_value=page_count, step=1, key="dm_page", label_visibility="collapsed")
    with next_col:
        st.button("다음 ›", on_click=move_page, args=(1,), disabled=st.session_state["dm_page"] >= page_count, use_container_width=True)
    st.caption(f"{page:,} / {page_count:,} 페이지")
else:
    page = 1


def day_label(value):
    try:
        d = date.fromisoformat(value)
        return f"{d.year}년 {d.month}월 {d.day}일 {'월화수목금토일'[d.weekday()]}요일"
    except ValueError:
        return value


def render_text(text, time=""):
    # Escape imported text; never interpret message content as HTML.
    escaped = html.escape(str(text)).replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")
    suffix = f'<span class="dm-time">{html.escape(time)}</span>' if time else ""
    st.markdown(f'<div class="dm-row"><div class="dm-bubble">{escaped}</div>{suffix}</div>', unsafe_allow_html=True)


def render_empty(label):
    st.markdown(f'<div class="dm-empty">{html.escape(label)}</div>', unsafe_allow_html=True)

last_day = None
for message in rows[(page-1)*page_size:page*page_size]:
    day = message["date"][:10]
    if day != last_day:
        st.markdown(f'<div class="dm-date">{html.escape(day_label(day))}</div>', unsafe_allow_html=True)
        last_day = day
    time = message["date"][11:16]
    parts = [p for p in message["parts"] if p.get("type") in ("image", "video", "text") and (p.get("type") != "text" or str(p.get("text", "")).strip())]
    with st.chat_message("assistant", avatar=profile_avatar):
        if not parts:
            render_empty("빈 메시지")
        for i, part in enumerate(parts):
            typ = part.get("type")
            last = i == len(parts)-1
            if typ == "text":
                render_text(part.get("text", ""), time if last else "")
            elif typ == "image":
                path = local_file(part.get("path"))
                if path:
                    st.image(str(path), width=300)
                else:
                    render_empty("사진을 찾을 수 없어요.")
            elif typ == "video":
                path = local_file(part.get("path"))
                thumb = local_file(part.get("thumbnailPath"))
                video_key = f"{message['id']}-{i}"
                if path and st.session_state.get("active_video") == video_key:
                    st.video(str(path), format="video/mp4")
                elif path:
                    if thumb:
                        st.image(str(thumb), width=220)
                    if st.button("▶ 동영상 재생", key=f"play-{video_key}"):
                        st.session_state["active_video"] = video_key
                        st.rerun()
                else:
                    if thumb:
                        st.image(str(thumb), width=220)
                    render_empty("동영상 원본 없음")
        if not parts or parts[-1].get("type") != "text":
            st.markdown(f'<div class="dm-media-time">{html.escape(time)}</div>', unsafe_allow_html=True)
