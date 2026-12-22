"""M-005: 랜드마크 '★…' 이름표가 주사위 목표 숫자 칸과 겹침 → 목표 숫자가 떠 있는 동안은 이름표를 그리지 않음 (2026-12-23)
사용: python3 -I patch_ui_b1c_lmtag.py <html>"""
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
a = """        (this._lmq = this._lmq || []).push(() => {
          c.save(); c.globalAlpha = _al == null ? 1 : Math.max(.85, _al);"""
assert s.count(a) == 1
s = s.replace(a, """        (this._lmq = this._lmq || []).push(() => {
          if (this.aimMap && this.aimMap.size) return; /* 목표 숫자가 떠 있는 동안은 숫자만 (M-005) */
          c.save(); c.globalAlpha = _al == null ? 1 : Math.max(.85, _al);""")
open(P, 'w', encoding='utf-8').write(s); print('ok')
