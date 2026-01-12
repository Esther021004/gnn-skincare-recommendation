# GNN Skincare Recommendation System

화장품 제품 추천을 위한 Graph Neural Network 기반 추천 시스템 프로젝트입니다.

## 📋 프로젝트 개요

이 프로젝트는 화장품 제품의 성분 정보를 기반으로 Graph Neural Network(GNN)를 활용하여 개인 맞춤형 제품 추천 시스템을 구축하는 것을 목표로 합니다.

## 📊 데이터

### 데이터 소스
- 올리영(Olive Young) 웹사이트에서 크롤링한 화장품 제품 정보
- 총 1,252개의 제품 데이터

### 데이터 구조
- **크림**: 557개 제품
- **스킨/토너**: 266개 제품
- **에센스/세럼/앰플**: 258개 제품
- **로션**: 133개 제품
- **미스트/오일**: 38개 제품

### 데이터 파일
- `data/final/merged_products.csv`: 통합된 모든 제품 데이터
- `data/final/products_*.csv`: 카테고리별 원본 데이터

### 데이터 컬럼
- `product_id`: 제품 고유 ID
- `category`: 제품 카테고리
- `brand`: 브랜드명
- `product_name`: 제품명
- `ingredient`: 성분 목록
- `product_rating`: 평점 (0-5점)

## 📁 프로젝트 구조

```
gnn_conference/
├── data/
│   ├── final/                    # 최종 통합 데이터
│   │   ├── merged_products.csv   # 통합 제품 데이터
│   │   └── products_*.csv        # 카테고리별 원본 데이터
│   └── early version/            # 초기 버전 데이터
├── data crawler code/            # 데이터 크롤링 코드
├── data processing code/         # 데이터 처리 코드
├── 데이터_분석_요약.md           # 데이터 분석 요약
└── 통합_데이터_분석_결과.md      # 통합 데이터 분석 결과
```

## 🔍 주요 분석 결과

### 평점 분석
- **평균 평점**: 4.80점
- **평점 분포**: 전체 제품의 95% 이상이 4.5점 이상

### 주요 성분
가장 많이 사용되는 성분 Top 5:
1. 글리세린 (93.13%)
2. 정제수 (88.02%)
3. 1,2-헥산다이올 (85.54%)
4. 다이프로필렌글라이콜 (84.58%)
5. 에틸헥실글리세린 (65.50%)

### 브랜드 다양성
- 총 283개의 브랜드
- 시장이 매우 분산되어 있음 (상위 브랜드도 2% 미만 점유율)

## 🚀 사용 방법

### 데이터 로드
```python
import pandas as pd

# 통합 데이터 로드
df = pd.read_csv('data/final/merged_products.csv', encoding='utf-8-sig')
print(f"총 제품 수: {len(df)}개")
```

### 데이터 분석
자세한 분석 결과는 다음 파일을 참고하세요:
- `데이터_분석_요약.md`: 원본 데이터 파일별 분석
- `통합_데이터_분석_결과.md`: 통합 데이터 상세 분석

## 📝 데이터 수집

데이터는 `data crawler code/` 디렉토리의 크롤링 스크립트를 사용하여 수집되었습니다.

## 🔧 기술 스택

- Python 3.7+
- pandas
- numpy
- openpyxl (Excel 파일 처리)

## 📄 라이선스

이 프로젝트는 교육 및 연구 목적으로 사용됩니다.

## 👥 기여자

- Esther021004

## 📞 문의

프로젝트에 대한 문의사항이 있으시면 이슈를 등록해주세요.

---

**참고**: 이 프로젝트는 GNN(Graph Neural Network)을 활용한 화장품 추천 시스템 개발을 위한 데이터 수집 및 전처리 단계입니다.
