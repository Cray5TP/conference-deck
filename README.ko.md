<p align="center"><img src="assets/hero.ko.png" alt="Markdown in. Editable deck out. 14장을 0.18초에 만들고, 편집 가능한 도형 111개." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/tests-16_passing-00a888?style=flat-square" alt="테스트 16개 통과">
  <img src="https://img.shields.io/badge/lint-5%2F5_planted_problems_caught-e76624?style=flat-square" alt="심어 둔 문제 5개 중 5개 검출">
</p>

<h1 align="center">🎞️ 14장짜리 학회 발표 자료를 0.18초에 만들고,<br>글자는 전부 그대로 고칠 수 있어요.</h1>

<h3 align="center">confdeck은 Markdown 파일 하나와 그림 파일로 학회 발표용 PowerPoint를 만들어요. 진짜 텍스트 상자, 기본 표, 번호 붙은 그림 설명이 들어가고, 만든 뒤 점검까지 해 줘요.<br>이 저장소의 14장짜리 예제 발표로 직접 잰 값이에요. 추정치가 아니에요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⚡ 0.18초</h2><b>14장 생성 시간</b><br><sub>10회 중앙값 · 파이썬 시작 포함 셸에서는 1.08초</sub></td>
<td align="center" width="33%"><h2>✏️ 111개</h2><b>편집 가능한 도형, 글자 3,228자</b><br><sub>같은 슬라이드를 스크린샷으로 만든 파일은 0개</sub></td>
<td align="center" width="33%"><h2>🔎 5 / 5</h2><b>심어 둔 문제를 점검기가 모두 찾아요</b><br><sub>오탐 0건 · 깨끗한 발표에서는 0건</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/thumbs.ko.png" alt="PowerPoint로 렌더링한 예제 발표 14장 전체" width="100%"></p>

<p align="center"><sub>예제 발표(<code>examples/talk.md</code>, 합성 데이터만 사용)를 PowerPoint로 렌더링한 모습이에요. 슬라이드 종류는 Markdown 내용에서 자동으로 정해져요.</sub></p>

<p align="center"><img src="assets/slides.gif" alt="14장을 차례로 넘기는 모습" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전후 비교" width="100%"></p>

왼쪽은 예제 발표의 Markdown 원문이에요. 오른쪽은 `confdeck build`가 만든 14장 중 6장을 PNG로 렌더한 모습이고, PowerPoint 파일 자체에는 편집 가능한 텍스트 상자와 표가 그대로 있어요. `python analysis/before_after.py`로 다시 만들어요.

## 🤔 왜 만들었나요

학회 발표는 거의 비슷한 열 가지 슬라이드로 이루어져요. 제목, 구역 구분, 글머리표, 번호 붙은 그림, 수식, 표, 핵심 메시지, 참고문헌, 백업이에요. 손으로 하나씩 맞추면 오후 한나절이 가요. 이미지로 내보내면 현장에서 오타 하나도 못 고쳐요. confdeck은 글자, 표, 그림 설명을 PowerPoint 기본 개체로 남겨서, 원본이 아니라 PowerPoint에서 바로 고칠 수 있어요.

| Markdown에 쓰는 것 | 만들어지는 것 |
|---|---|
| 머리말: `title`, `authors`(소속 번호 포함), `venue`, `date`, `theme` | 위첨자 소속이 붙은 제목 슬라이드 |
| `# 구역` | 구역 슬라이드와, 해당 구역 모든 슬라이드 위쪽의 탭 |
| `## 제목` + `- 글머리표` | 글머리표 슬라이드 (글자 크기가 26 → 18 pt로 줄며 맞춰요) |
| `![설명](fig.png)` | 비율 유지로 맞춘 그림, 자동 "Fig. N." 설명, 대체 텍스트 |
| 그림 + 글머리표 | 2단 슬라이드 |
| `$$ LaTeX $$` | 수식 (matplotlib mathtext로 투명 PNG, LaTeX 원문은 대체 텍스트에 보관) |
| Markdown 표 | PowerPoint 기본 표 |
| `> key: 메시지` | 슬라이드 아래 강조 띠 |
| `Note: 내용` | 발표자 노트 |
| `## References` + 번호 목록 | 번호 붙은 참고문헌 (길면 여러 장으로 나눠요) |
| `---backup---` | 이후 슬라이드는 백업 구분 슬라이드와 "Backup" 탭 |

`confdeck lint talk.pptx`도 있어요. 글자 18 pt 미만, 글머리표 6개 초과, 상자를 넘치는 글(추정), 설명 없는 그림, 빠진 슬라이드 번호를 찾아요.

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="터미널: 설치, 예제 빌드, 점검, 일부러 망가뜨린 발표 점검" width="88%"></p>

```bash
git clone https://github.com/Cray5TP/conference-deck && cd conference-deck
pip install .

confdeck build examples/talk.md -o talk.pptx --16x9   # --theme navy|mono|forest, 기본은 4:3
confdeck lint talk.pptx                               # 문제가 있으면 종료 코드 1
```

Python 3.9 이상, `python-pptx`, `pyyaml`, `matplotlib`이 필요해요. 만들고 점검할 때 PowerPoint는 필요 없어요. 가장 작은 예시는 이래요.

```markdown
---
title: "My talk"
authors: [{name: Jane Doe, aff: 1}]
affiliations: [Example University]
venue: Example Conference
date: 1 May 2027
---

# Results

## Main finding
- First point with E~g~ and cm^-1^ and **bold**
> key: One sentence the audience must keep
Note: What to say here.
```

문장 안에서는 `**굵게**`, `^위첨자^`, `~아래첨자~`, 그리고 글머리표 속 `$\alpha$` 같은 그리스 문자를 쓸 수 있어요.

## 📊 결과

<table align="center">
<tr>
<td align="center" width="50%"><img src="assets/fig1-planted.ko.png" alt="심어 둔 문제 5개 중 5개 검출"><br><sub><b>Fig. 1</b> 문제 5개를 일부러 심은 발표: 점검기가 5개를 모두 찾았고 다른 것은 하나도 보고하지 않았어요.</sub></td>
<td align="center" width="50%"><img src="assets/fig2-editable.ko.png" alt="편집 가능 도형 111개 대 0개"><br><sub><b>Fig. 2</b> confdeck 발표는 편집 가능한 도형 111개(글자 3,228자), 슬라이드 스크린샷 발표는 0개예요.</sub></td>
</tr>
<tr>
<td align="center" width="50%"><img src="assets/fig3-build.ko.png" alt="10회 빌드 시간"><br><sub><b>Fig. 3</b> 14장 예제 빌드 시간: 중앙값 0.176초(최소 0.145, 최대 0.226). 점검은 32 ms예요.</sub></td>
<td align="center" width="50%"><img src="assets/fig4-size.ko.png" alt="파일 크기 564 KB 대 751 KB"><br><sub><b>Fig. 4</b> 파일 크기: 편집 가능한 564 KB, 1280 px 전체 슬라이드 PNG로는 751 KB예요.</sub></td>
</tr>
</table>

측정 방법: `python analysis/bench.py`(결과 `analysis/results.json`), Windows 11, Python 3.12.8, python-pptx 1.0.2, 2026-12-13. 빌드 시간은 파싱 + 수식 렌더 + 배치 + 저장이고, 수식 캐시를 비운 채 10번 연속 돌렸어요. 문제를 심은 발표(`analysis/bad.md`)는 Markdown으로 3개(글머리표 8개, 설명 없는 그림, 들어가지 않는 글)와, 만든 파일에 직접 2개(12 pt 글자, 지운 슬라이드 번호 필드)를 넣었어요. 이미지 전용 발표는 같은 14장을 PowerPoint로 렌더링한 썸네일로 만들었어요. 썸네일은 PowerPoint(COM)가 PDF로 저장하고 PyMuPDF가 PNG로 바꿨어요(`analysis/render_pptx.py`, PATH에 `soffice`가 있으면 LibreOffice를 대신 써요). 썸네일 그림은 눈으로 확인했어요.

## ⚙️ 동작 방식

1. `confdeck/parse.py`가 머리말(YAML)을 읽고 Markdown을 한 줄씩 훑어요. `#`은 구역, `##`은 슬라이드를 시작해요. 그림, `$$` 블록, 표, `> key:`, `Note:` 줄은 현재 슬라이드에 붙어요. 슬라이드 종류는 안에 든 내용으로 정해져요.
2. `confdeck/build.py`가 빈 "Title Only" 레이아웃 위에 인치 단위로 배치해요(그래서 PowerPoint 개요 보기에도 진짜 제목이 남아요). python-pptx의 텍스트 상자, 기본 표, 그림을 써요. 글머리표는 PowerPoint 기본 서식이고 슬라이드 번호는 진짜 슬라이드 번호 필드예요.
3. `confdeck/metrics.py`가 글 높이를 추정해요(평균 글자 폭 0.53 em, 줄 간격 1.2). 빌더는 이 값으로 글자를 18 pt까지 줄이고, 점검기는 같은 추정으로 넘침을 찾아요.
4. `confdeck/lint.py`는 어떤 `.pptx`든 읽어서 슬라이드별로 문제를 알려 줘요. 탭, 바닥글, 슬라이드 번호는 18 pt 규칙에서 빼요.

테마는 `navy`(기본, `#1F3864` + 주황 `#ED7D31` 띠), `mono`, `forest`예요. 글꼴은 Arial이고 동아시아 글꼴로 Pretendard를 지정해 둬요.

## ⚠️ 한계

- 수식은 그림이에요(matplotlib mathtext가 흔한 LaTeX는 되지만 전부는 아니에요). LaTeX 원문은 대체 텍스트에 남지만 PowerPoint 기본 수식은 아니에요.
- 넘침 검사는 추정이에요. 아슬아슬한 경우를 놓치거나, 드물게 들어가는 상자를 잘못 짚을 수 있어요. 발표 전에 한 번은 열어 보세요.
- 레이아웃은 고정이에요(사용자 템플릿은 아직 없어요). README의 수치는 한 대의 PC와 예제 발표 하나에서 나온 값이고, 빌드 시간은 그림 크기에 따라 달라져요.
- 썸네일은 Windows의 PowerPoint로 렌더링했어요. Keynote와 Google Slides에서는 확인하지 못했고, 이 PC에는 LibreOffice가 없어서 그 경로는 시험하지 못했어요.
- 글머리표는 한 단계까지만 중첩돼요. `^위첨자^`/`~아래첨자~` 표시는 겹쳐 쓸 수 없어요.

## ⭐ 도움이 되었다면

별을 눌러 주시면 다른 분들이 찾기 쉬워져요. 안 되는 `talk.md`를 붙인 이슈가 가장 도움이 되는 버그 제보예요.

## 📄 라이선스

MIT, [LICENSE](LICENSE)를 보세요. 예제 발표와 모든 그림은 이 저장소를 위해 만든 합성 자료예요.
