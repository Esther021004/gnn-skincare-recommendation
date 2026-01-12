import os
import re
import time
import pandas as pd
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeoutError

CATEGORY = "미스트/오일"
START_URL = "https://www.oliveyoung.co.kr/store/display/getMCategoryList.do?dispCatNo=100000100010010&isLoginCnt=0&aShowCnt=0&bShowCnt=0&cShowCnt=0&t_page=%EB%A1%9C%EC%BC%80%EC%9D%B4%EC%85%98_%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%EA%B4%80&t_click=%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC%ED%83%AD_%EC%A4%91%EC%B9%B4%ED%85%8C%EA%B3%A0%EB%A6%AC&t_1st_category_type=%EB%8C%80_%EC%8A%A4%ED%82%A8%EC%BC%80%EC%96%B4&t_2nd_category_type=%EC%A4%91_%EB%AF%B8%EC%8A%A4%ED%8A%B8/%EC%98%A4%EC%9D%BC"
OUT_CSV = "table2_mist_oil_basic.csv"

MAX_SCROLL_PER_PAGE = 30      # 한 페이지에서 상품 로딩을 위한 스크롤 횟수
SCROLL_WAIT_MS = 650
POLITE_SLEEP_SEC = 0.7        # 너무 빠르면 차단 위험

def normalize_url(href: str) -> str:
    """URL 정규화"""
    if href.startswith("/"):
        return "https://www.oliveyoung.co.kr" + href
    return href

def load_existing():
    """기존 CSV 파일이 있으면 로드"""
    if os.path.exists(OUT_CSV):
        df = pd.read_csv(OUT_CSV)
        seen = set(df["product_url"].astype(str).tolist())
        return df, seen
    return pd.DataFrame(columns=["product_id", "category", "brand", "product_name", "product_url"]), set()

def click_view_48(page):
    """VIEW 48 있으면 클릭"""
    try:
        page.locator("text=48").first.click(timeout=1200)
        page.wait_for_timeout(800)
    except:
        pass

def scroll_for_loading_products(page, max_scroll=MAX_SCROLL_PER_PAGE, verbose=False):
    """
    ✅ 상품 lazy-load를 끝까지 붙이기 위한 스크롤
    (페이지네이션으로 내려가는 것과는 목적이 다름)
    """
    if verbose:
        print(f"  📜 상품 로딩을 위한 스크롤 시작 (최대 {max_scroll}회)...")
    
    last_cnt = -1
    stable = 0
    for i in range(max_scroll):
        page.mouse.wheel(0, 2800)
        page.wait_for_timeout(SCROLL_WAIT_MS)

        cnt = page.locator('a[href*="getGoodsDetail.do"]').count()
        if cnt == last_cnt:
            stable += 1
        else:
            stable = 0
            last_cnt = cnt

        # 몇 번 연속 변화 없으면 로딩 완료로 판단
        if stable >= 2:
            if verbose:
                print(f"  ✅ 상품 로딩 완료 ({i+1}회 스크롤, {cnt}개 상품 발견)")
            break
    
    if verbose and stable < 2:
        print(f"  ✅ 스크롤 완료 ({max_scroll}회, {last_cnt}개 상품 발견)")

def scroll_to_pagination_bottom(page):
    """
    ✅ 페이지 이동을 위해 '맨 아래 페이지네이션'이 화면에 보이도록 끝까지 내려감
    """
    page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
    page.wait_for_timeout(700)

def extract_products_on_page(page, seen_urls: set, verbose=False):
    """현재 페이지에서 제품 정보 추출"""
    rows = []
    cards = page.locator('a[href*="getGoodsDetail.do"]')
    n = cards.count()
    
    if verbose:
        print(f"  🔍 발견된 상품 카드: {n}개")

    for i in range(n):
        a = cards.nth(i)
        href = a.get_attribute("href")
        if not href:
            continue

        product_url = normalize_url(href)
        if product_url in seen_urls:
            continue

        container = a.locator("xpath=ancestor::li[1]")

        brand = None
        for sel in [".tx_brand", ".prd_brand", ".brand"]:
            loc = container.locator(sel)
            if loc.count() > 0:
                t = loc.first.inner_text().strip()
                if t:
                    brand = t
                    break

        name = None
        for sel in [".tx_name", ".prd_name", ".name"]:
            loc = container.locator(sel)
            if loc.count() > 0:
                t = loc.first.inner_text().strip()
                if t and len(t) >= 2:
                    name = t
                    break

        if not name:
            try:
                name = a.inner_text().strip()
            except:
                name = None

        rows.append({
            "brand": brand,
            "product_name": name,
            "category": CATEGORY,
            "product_url": product_url
        })
        seen_urls.add(product_url)

    if verbose:
        new_count = len(rows)
        duplicate_count = n - new_count
        print(f"  📦 새로 수집된 제품: {new_count}개 (중복 제외: {duplicate_count}개)")

    return rows

def get_current_page_num(page) -> int:
    """
    페이지네이션에서 현재 페이지를 찾기
    - 보통 현재 페이지는 strong / on / active 처리됨
    """
    # 강하게 현재 페이지 표시
    for sel in ["div.pageing strong", "strong.on", "a.on", "span.on", "a.active", "span.active", "strong"]:
        loc = page.locator(sel)
        if loc.count() > 0:
            txt = loc.first.inner_text().strip()
            if txt.isdigit():
                return int(txt)

    # fallback: 페이지네이션 숫자 중 첫 번째를 현재로 가정(최후)
    try:
        nums = page.locator("div.pageing a").filter(has_text=re.compile(r"^\d+$"))
        if nums.count() > 0:
            return int(nums.first.inner_text().strip())
    except:
        pass
    
    # 더 넓은 범위로 시도
    try:
        nums = page.locator("a, button").filter(has_text=re.compile(r"^\d+$"))
        if nums.count() > 0:
            # 각 숫자 요소를 확인하여 현재 페이지 찾기
            for i in range(nums.count()):
                elem = nums.nth(i)
                classes = elem.get_attribute("class") or ""
                if "on" in classes or "active" in classes or "current" in classes:
                    txt = elem.inner_text().strip()
                    if txt.isdigit():
                        return int(txt)
            # 클래스로 찾지 못하면 첫 번째 숫자를 현재 페이지로 가정
            txt = nums.first.inner_text().strip()
            if txt.isdigit():
                return int(txt)
    except:
        pass
    
    raise RuntimeError("현재 페이지 번호를 찾지 못했습니다.")

def click_page_number(page, target: int, verbose=False) -> bool:
    """
    ✅ 맨 아래 페이지네이션에서 target 숫자를 클릭하여 페이지 이동
    """
    if verbose:
        print(f"    🔍 {target}번 페이지 링크 찾는 중...")
    
    # 페이지네이션이 보이게 맨 아래로 이동
    scroll_to_pagination_bottom(page)

    # "pageing" 영역 안의 숫자 a 태그를 우선으로 찾기
    loc = None
    try:
        temp_loc = page.locator("div.pageing a").filter(has_text=re.compile(rf"^{target}$"))
        if temp_loc.count() > 0:
            txt = temp_loc.first.inner_text().strip()
            if txt == str(target):
                loc = temp_loc.first
                if verbose:
                    print(f"    ✅ {target}번 페이지 링크 발견 (div.pageing)")
    except:
        pass
    
    # fallback: 전체 a 중 숫자 찾기
    if loc is None:
        try:
            temp_loc = page.locator("a").filter(has_text=re.compile(rf"^{target}$"))
            if temp_loc.count() > 0:
                txt = temp_loc.first.inner_text().strip()
                if txt == str(target):
                    loc = temp_loc.first
                    if verbose:
                        print(f"    ✅ {target}번 페이지 링크 발견 (전체 검색)")
        except:
            pass

    if loc is None:
        if verbose:
            print(f"    ❌ {target}번 페이지 링크를 찾을 수 없습니다.")
        return False

    # 이동 감지를 위해 첫 상품 href 기록
    before_href = None
    try:
        before_href = page.locator('a[href*="getGoodsDetail.do"]').first.get_attribute("href")
    except:
        pass

    try:
        if verbose:
            print(f"    👆 {target}번 페이지 클릭 중...")
        loc.click(timeout=2000)
    except PWTimeoutError:
        if verbose:
            print(f"    ❌ {target}번 페이지 클릭 타임아웃")
        return False
    except Exception as e:
        if verbose:
            print(f"    ❌ {target}번 페이지 클릭 실패: {e}")
        return False

    # 컨텐츠 변경 대기: 첫 상품 링크가 바뀌는지 확인
    if verbose:
        print(f"    ⏳ 페이지 로딩 대기 중...")
    for wait_count in range(30):
        page.wait_for_timeout(250)
        try:
            now_href = page.locator('a[href*="getGoodsDetail.do"]').first.get_attribute("href")
            if before_href and now_href and now_href != before_href:
                if verbose:
                    print(f"    ✅ 페이지 로딩 완료 ({wait_count * 0.25:.1f}초 소요)")
                return True
        except:
            pass

    # 첫 상품이 바뀌지 않아도 최소 대기 시간이 지났으면 성공으로 간주
    if verbose:
        print(f"    ⚠️  페이지 변화 확인 불가, 계속 진행...")
    return True

def scrape_all(headless=True, verbose=True):
    """모든 페이지 크롤링"""
    df, seen = load_existing()
    
    if verbose:
        print("="*60)
        print("🚀 올리브영 크롤러 시작 (미스트/오일 카테고리)")
        print("="*60)
        print(f"카테고리: {CATEGORY}")
        print(f"시작 URL: {START_URL}")
        print(f"Headless 모드: {headless}")
        if len(df) > 0:
            print(f"기존 데이터: {len(df)}개 제품 발견")
        print("="*60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
            locale="ko-KR"
        )

        if verbose:
            print("\n🌐 페이지 로딩 중...")
        page.goto(START_URL, wait_until="networkidle")
        
        if verbose:
            print("⚙️  VIEW 48 설정 시도...")
        click_view_48(page)
        if verbose:
            print("  ✅ VIEW 48 설정 완료 (없으면 건너뜀)")

        page_idx = 0

        while True:
            page_idx += 1
            if verbose:
                print(f"\n{'='*60}")
                print(f"📄 [페이지 {page_idx}] 크롤링 시작")
                print(f"{'='*60}")

            # 현재 페이지 번호 확인
            try:
                cur = get_current_page_num(page)
                if verbose:
                    print(f"📍 현재 페이지 번호: {cur}번")
            except Exception as e:
                if verbose:
                    print(f"⚠️  페이지 번호 확인 실패: {e}")
                cur = page_idx  # fallback

            # 1) 이 페이지의 상품을 끝까지 로드 (스크롤)
            scroll_for_loading_products(page, verbose=verbose)

            # 2) 상품 추출
            if verbose:
                print("📋 제품 정보 추출 중...")
            rows = extract_products_on_page(page, seen, verbose=verbose)
            
            if rows:
                # DataFrame에 추가
                new_df = pd.DataFrame(rows)
                df = pd.concat([df, new_df], ignore_index=True)

            # 3) 체크포인트 저장 (중복 제거 포함)
            df = df.drop_duplicates(subset=["product_url"]).reset_index(drop=True)
            # product_id를 1부터 순서대로 할당
            df["product_id"] = range(1, len(df) + 1)
            # 컬럼 순서: product_id, category, brand, product_name, product_url
            df = df[["product_id", "category", "brand", "product_name", "product_url"]]
            df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
            
            if verbose:
                print(f"\n💾 저장 완료!")
                print(f"  └─ 이번 페이지 신규 제품: {len(rows)}개")
                print(f"  └─ 총 누적 제품 수: {len(df)}개")
                print(f"  └─ 저장 파일: {OUT_CSV}")
            else:
                print(f"[Page {cur}] new={len(rows)} total={len(df)}")

            # 4) 다음 페이지 번호 클릭 (맨 아래로 내려가서)
            nxt = cur + 1
            if verbose:
                print(f"\n➡️  다음 페이지 이동 시도 ({cur}번 → {nxt}번)...")
            
            moved = click_page_number(page, nxt, verbose=verbose)
            if not moved:
                if verbose:
                    print("\n" + "="*60)
                    print("✅ 모든 페이지 크롤링 완료!")
                    print(f"  └─ 마지막 페이지: {cur}번")
                    print(f"  └─ 총 제품 수: {len(df)}개")
                    print("="*60)
                else:
                    print(f"[Done] 다음 페이지 번호를 못 찾아 종료합니다.")
                break

            time.sleep(POLITE_SLEEP_SEC)

        browser.close()

    if verbose:
        print(f"\n✅ 최종 완료: {OUT_CSV} / rows={len(df)}")
    return df

if __name__ == "__main__":
    import sys
    
    # 명령줄 인자로 headless 모드 제어 (기본값: False - 브라우저 보이기)
    headless_mode = "--headless" in sys.argv if len(sys.argv) > 1 else False
    verbose_mode = "--quiet" not in sys.argv  # --quiet가 없으면 verbose 모드
    
    print("\n💡 팁: 브라우저를 보려면 headless=False로 설정하세요")
    print("   크롤링 진행 상황을 실시간으로 확인할 수 있습니다!\n")
    
    df2 = scrape_all(headless=headless_mode, verbose=verbose_mode)
    
    print("\n" + "="*60)
    print("📋 최종 결과 요약")
    print("="*60)
    print(df2.head(10))
    print(f"\n📊 총 상품 수: {len(df2)}개")
    print(f"💾 저장 파일: {OUT_CSV}")
    print("="*60)

