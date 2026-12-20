"""모두의마블 UI 개편 1차 (patch_art_a 뒤) - 2026-12-20
종호 님 16:05 "벌써 ai스러운데" → "화면 UI", "숫자 동그라미·바늘 그림" / "진짜 모바일 게임 UI처럼" /
"모든 작업 지피티랑 상의하라고 gpt가 검수 및 기획다해".
GPT 기획검수(채팅 'UI 기획 검수 보고서', 대상 f71985d) 1차 범위: 미리보기 오류, 숫자 핀, 바늘, 게이지.
1) 도착 칸 미리보기: 한 칸에 여러 숫자가 모이면 마지막 숫자만 남던 문제 (신의 손 블록으로 막힌 칸)
   → 칸마다 숫자 목록을 모으고, 겨눈 칸은 겨눈 숫자, 나머지는 '5+' (GPT 결과검수: 홀짝이면 5~11은 틀린 표현, 작은 핀에 범위는 안 읽힘).
"""
import sys
path = sys.argv[1]
s = open(path, encoding='utf-8').read()


def rep(a, b, count=1):
    global s
    n = s.count(a)
    assert n == count, (n, a[:100])
    s = s.replace(a, b)


# ---------- 1) 미리보기: 같은 칸 숫자 덮어쓰기 ----------
rep("""            map.set(cur, s);
            if (s === curTarget) targetTile = cur;
          }
          this.view.aimMap = map;""", """            if (!map.has(cur)) map.set(cur, []);
            map.get(cur).push(s);
            if (s === curTarget) targetTile = cur;
          }
          /* 한 칸에 여러 숫자가 모이면(막힌 칸) 겨눈 칸은 겨눈 숫자, 나머지는 범위로 */
          for (const [tile, list] of map) map.set(tile, tile === targetTile ? String(curTarget) : (list.length > 1 ? list[0] + '+' : String(list[0])));
          this.view.aimMap = map;""", 2)
# 범위 글자(5~12)는 조금 작게
rep("""        c.font = `900 ${Math.round(rad * 1.05)}px ${FONT}`;""",
    """        c.font = `900 ${Math.round(rad * (String(diceNum).length > 2 ? .62 : 1.05))}px ${FONT}`;""")

# ---------- 2) 도착 칸 숫자: 무광 장난감 표지 핀 그림 (GPT 기획: 버터색 일반 / 산호색 겨눈 칸, 아래 꼭지가 칸을 가리킴, 숫자는 게임 글자) ----------
rep("""        if (_bIm) { c.shadowBlur = 0; const bs = rad * 2.5; c.drawImage(_bIm, p.x - bs / 2, p.y - bs / 2, bs, bs); }
        else { c.beginPath(); c.arc(p.x, p.y, rad, 0, 6.3); c.fill(); c.stroke(); }""", """        if (_bIm && _bA.pinFoot) { /* 핀: 꼭지 끝을 칸 위에, 숫자는 판 가운데 */
          c.shadowBlur = 0;
          const tip = this.tileScreen(t.i, z + .06), bw = Math.max(isCurAim ? 24 : 18, this.U * (isCurAim ? .6 : .44)), bh = bw * _bIm.naturalHeight / _bIm.naturalWidth;
          const top = tip.y - bh * _bA.pinFoot;
          c.drawImage(_bIm, tip.x - bw / 2, top, bw, bh);
          const cy = top + bh * .46, ds = String(diceNum);
          c.font = `900 ${Math.round(bw * (ds.length > 2 ? .36 : ds.length > 1 ? .46 : .54))}px ${FONT}`;
          c.lineJoin = 'round'; c.lineWidth = 0;
          c.fillStyle = isCurAim ? '#ffffff' : '#22304f';
          c.fillText(ds, tip.x, cy + 1);
          if (isCurAim) {
            c.font = `900 ${Math.max(11, Math.round(this.U * .15))}px ${FONT}`; c.lineWidth = 3; c.strokeStyle = 'rgba(30,36,60,.85)'; c.fillStyle = '#fff';
            const nm = t.n || ''; c.strokeText(nm, tip.x, top - 8); c.fillText(nm, tip.x, top - 8);
          }
          c.restore(); return;
        }
        if (_bIm) { c.shadowBlur = 0; const bs = rad * 2.5; c.drawImage(_bIm, p.x - bs / 2, p.y - bs / 2, bs, bs); }
        else { c.beginPath(); c.arc(p.x, p.y, rad, 0, 6.3); c.fill(); c.stroke(); }""")
rep("""arc: 'arc_a01.webp', btn_pink: 'btn_pink_a01.webp', btn_blue: 'btn_blue_a01.webp', btn_cream: 'btn_cream_a01.webp' /* 다음: badge_y·badge_r·needle 그림이 생기면 여기에 넣기 (코드는 준비됨) */""",
    """arc: 'arc_a01.webp', btn_pink: 'btn_pink_a01.webp', btn_blue: 'btn_blue_a01.webp', btn_cream: 'btn_cream_a01.webp',
    badge_y: 'badge_y_a02.webp', badge_r: 'badge_r_a02.webp' /* 도착 칸 표지 핀 (제미나이, 2026-12-20 GPT 기획) */""")
rep("""        a.soilBand = .6;""", """        a.soilBand = .6;
        a.pinFoot = .988; /* 핀 그림에서 꼭지 끝 높이(위에서부터 비율, cut_sheet foot_y) */""")

# ---------- 3) 게이지 바늘: 산호색 장난감 바늘 그림 (회전 중심 = 그림 높이의 85.5%, 잘라낸 그림에서 잼) ----------
rep("""    badge_y: 'badge_y_a02.webp', badge_r: 'badge_r_a02.webp' /* 도착 칸 표지 핀 (제미나이, 2026-12-20 GPT 기획) */""",
    """    badge_y: 'badge_y_a02.webp', badge_r: 'badge_r_a02.webp', /* 도착 칸 표지 핀 (제미나이, 2026-12-20 GPT 기획) */
    needle: 'needle_a02.webp' /* 게이지 바늘 (산호색, 제미나이) */""")
rep("""        a.pinFoot = .988;""", """        a.pinFoot = .988;
        a.needleHub = .855; /* 바늘 그림에서 회전 중심 높이(위에서부터 비율) */""")

# ---------- 4) 게이지 크기·위치 (GPT: 판 너비 32~35%, 128~178px, 판 아래쪽을 덜 가리게 조금 위로) ----------
rep("""        const gw = Math.max(140, Math.min(210, bw * .36));""", """        const gw = Math.max(128, Math.min(178, bw * .33));""")
rep("""st.setProperty('--my', (m.y + gw * .2).toFixed(1) + 'px');""", """st.setProperty('--my', (m.y + gw * .1).toFixed(1) + 'px');""")
rep("""body.myRoll{--rbw:max(60px, calc(var(--gw) * .36));--obw:max(48px, calc(var(--gw) * .25))}""",
    """body.myRoll{--rbw:max(58px, calc(var(--gw) * .36));--obw:max(48px, calc(var(--gw) * .25))}""")

# 바늘 끝이 색 띠 가운데까지 닿게 (ROLL 단추에 가려지는 부분 빼고 보이도록)
rep("""const nh = R + 10, nw = nh * NDL.naturalWidth / NDL.naturalHeight, hub = MB.ART_A.needleHub || .93;""",
    """const hub = MB.ART_A.needleHub || .93, nh = (R + 6) / hub, nw = nh * NDL.naturalWidth / NDL.naturalHeight;""")

# ---------- 5) 아래 안내줄·홀짝 글자: 이모지 빼고 짧게 (GPT 3-6: '5칸 · 평택고덕 · 90%') ----------
rep("""          live.textContent = (hold && !isHolding)
            ? `${oeBadge}[ROLL]을 꾹 누르면 바늘이 움직여요 — 원하는 숫자에서 손을 떼세요!`
            : `${oeBadge}현재 바늘: 🎲${out.target} (${destName}) · 적중률 ${pPct}% — ${hold ? '지금 손을 떼세요!' : '지금 [ROLL] 탭!'}`;""",
"""          const _lv = (hold && !isHolding) ? 'ROLL을 꾹 눌러요' : `${parity === 'odd' ? '홀수 · ' : parity === 'even' ? '짝수 · ' : ''}${out.target}칸 · ${destName} · ${pPct}%`;
          if (live.textContent !== _lv) live.textContent = _lv; /* 바뀔 때만 고침 */""")
rep("""          live.textContent = `현재 조준: 🎲${out.target} (${destName}) · 판정 ${out.rating} (정확도 ${Math.round(out.pExact * 100)}%)`;""",
"""          const _lv = `${out.target}칸 · ${destName} · ${Math.round(out.pExact * 100)}%`;
          if (live.textContent !== _lv) live.textContent = _lv;""")
rep("""parity === 'odd' ? `✔ON(${oeLeft})` : `${oeLeft}회`;""", """`${oeLeft}회`;""")
rep("""parity === 'even' ? `✔ON(${oeLeft})` : `${oeLeft}회`;""", """`${oeLeft}회`;""")

# ---------- 6) GPT 결과검수(v417) 반영 ----------
# 막힌 칸: 겨눈 숫자보다 덜 가면 안내줄에 '목표 12 · 5칸 이동'
rep("""            if (s === curTarget) targetTile = cur;
          }""", """            if (s === curTarget) { targetTile = cur; this.view.aimMoved = (cur - me.pos + 32) % 32; }
          }""", 2)
rep("""`${parity === 'odd' ? '홀수 · ' : parity === 'even' ? '짝수 · ' : ''}${out.target}칸 · ${destName} · ${pPct}%`;""",
    """`${parity === 'odd' ? '홀수 · ' : parity === 'even' ? '짝수 · ' : ''}${this.view.aimMoved != null && this.view.aimMoved < out.target ? `목표 ${out.target} · ${this.view.aimMoved}칸 이동` : out.target + '칸'} · ${destName} · ${pPct}%`;""")
rep("""          const _lv = `${out.target}칸 · ${destName} · ${Math.round(out.pExact * 100)}%`;""",
    """          const _lv = `${this.view.aimMoved != null && this.view.aimMoved < out.target ? `목표 ${out.target} · ${this.view.aimMoved}칸 이동` : out.target + '칸'} · ${destName} · ${Math.round(out.pExact * 100)}%`;""")
# 그리는 순서: 칸 이름표 → 일반 핀 → 겨눈 핀 (대기열을 끝까지 돌림: 도는 중에 뒤에 붙인 것도 그림)
rep("""this._lmq.forEach(f => f()); this._lmq = [];""", """for (let qi = 0; qi < this._lmq.length; qi++) this._lmq[qi](); this._lmq = [];""")
rep("""        if (this._lmq) this._lmq.push(_badge); else _badge();""",
    """        if (this._lmq) { const Q = this._lmq; Q.push(isCurAim ? () => Q.push(() => Q.push(_badge)) : () => Q.push(_badge)); } else _badge();""")

open(path, 'w', encoding='utf-8').write(s)
print('ok')
