import pandas as pd

# 유지할 키워드 목록
KEEP_KEYWORDS = {'지성', '건성', '복합성', '민감성', '약건성', '트러블성', '중성'}

# 파일 읽기
df = pd.read_csv('table1_lotion_reviews_dedup_filtered.csv')

print(f"원본 데이터: {len(df)}개 행")
print(f"처리 전 샘플:")
print(df[['product_id', 'user_id', 'user_keywords']].head(10))

# user_keywords 필터링 함수
def filter_keywords(keywords_str):
    if pd.isna(keywords_str) or keywords_str.strip() == '':
        return ''
    
    # " | "로 분리
    keywords_list = [k.strip() for k in keywords_str.split(' | ')]
    
    # 유지할 키워드만 필터링
    filtered = [k for k in keywords_list if k in KEEP_KEYWORDS]
    
    # 다시 " | "로 연결 (단일 키워드면 그대로 반환)
    if len(filtered) == 0:
        return ''
    elif len(filtered) == 1:
        return filtered[0]
    else:
        return ' | '.join(filtered)

# user_keywords 필터링 적용
df['user_keywords'] = df['user_keywords'].apply(filter_keywords)

# 빈 키워드인 행 확인
empty_keywords = df[df['user_keywords'] == '']
print(f"\n키워드가 모두 제거된 행: {len(empty_keywords)}개")

# 처리 후 샘플 출력
print(f"\n처리 후 샘플:")
print(df[['product_id', 'user_id', 'user_keywords']].head(20))

# 통계 출력
print(f"\n필터링 후 키워드 분포:")
keyword_counts = df[df['user_keywords'] != '']['user_keywords'].value_counts()
print(keyword_counts.head(20))

# 파일 저장 (임시 파일명으로 먼저 저장)
temp_file = 'table1_lotion_reviews_dedup_filtered_temp.csv'
df.to_csv(temp_file, index=False, encoding='utf-8-sig')
print(f"\n[완료] 파일 저장 완료: {temp_file}")
print(f"총 {len(df)}개 행 저장됨 (키워드 있는 행: {len(df[df['user_keywords'] != ''])}개)")
print(f"\n[주의] 원본 파일이 열려있을 수 있습니다. {temp_file}로 저장되었습니다.")
print(f"   원본 파일을 닫은 후 이 파일을 table1_lotion_reviews_dedup_filtered.csv로 이름을 변경하세요.")

