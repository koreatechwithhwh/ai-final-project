# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    with open(경로, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def 시간_변환(원값):
    """'8' 또는 '23:30~05:30'을 수면 시간(정수)으로 바꾼다."""
    if "~" not in 원값:
        return int(원값)
    시작, 끝 = 원값.split("~")
    시작시, 시작분 = map(int, 시작.split(":"))
    끝시, 끝분 = map(int, 끝.split(":"))
    # 자정을 넘기면 음수가 되므로 하루(1440분)로 나눈 나머지를 씀
    분 = ((끝시 * 60 + 끝분) - (시작시 * 60 + 시작분)) % 1440
    if 분 % 60 != 0:
        raise ValueError("정수 시간이 아님")
    return 분 // 60


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = 시간_변환(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 분류별_모으기(남김):
    """분류마다 수치를 목록으로 모은다."""
    값들 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 값들:
            값들[분류] = []
        값들[분류].append(값)
    return 값들


def 표_출력(제목, 결과, 단위):
    """분류별 결과를 큰 값부터 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(결과, key=lambda k: -결과[k]):
        print("  %-12s %10s %s" % (분류, format(결과[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    값들 = 분류별_모으기(남김)

    표_출력("분류별 합계", {k: sum(v) for k, v in 값들.items()}, 단위)
    표_출력("분류별 건수", {k: len(v) for k, v in 값들.items()}, "건")
    표_출력("분류별 최댓값", {k: max(v) for k, v in 값들.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = sum(값 for 날짜, 분류, 값 in 남김)
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 월별_합계(남김):
    """월마다 분류별 합계를 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        키 = (날짜[:7], 분류)  # '2026-03-04' -> '2026-03'
        결과[키] = 결과.get(키, 0) + 값
    return 결과


def 결과_저장(결과, 경로):
    """월별 합계를 CSV 파일로 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["월", "분류", "합계"])
        for (월, 분류), 합 in sorted(결과.items()):
            쓰기.writerow([월, 분류, 합])


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)

    월별 = 월별_합계(남김)
    print()
    print("[월별 합계]")
    for (월, 분류), 합 in sorted(월별.items()):
        print("  %s  %s  %d %s" % (월, 분류, 합, 설정["단위"]))
    결과_저장(월별, "월별_합계.csv")


if __name__ == "__main__":
    main()
