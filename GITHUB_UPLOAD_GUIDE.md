# GitHub 업로드 가이드

## 1. GitHub 저장소 생성

GitHub에서 새 저장소를 생성하세요:
1. GitHub에 로그인
2. 우측 상단의 "+" 버튼 클릭 → "New repository" 선택
3. Repository name: `gnn-skincare-recommendation`
4. Public 또는 Private 선택
5. "Create repository" 클릭
   - ⚠️ **중요**: README, .gitignore, license는 추가하지 마세요 (이미 로컬에 있음)

## 2. 원격 저장소 연결 및 푸시

터미널에서 다음 명령어를 실행하세요:

```bash
# 원격 저장소 추가 (Esther021004 사용자명 사용)
git remote add origin https://github.com/Esther021004/gnn-skincare-recommendation.git

# 기본 브랜치를 main으로 변경 (GitHub 기본값)
git branch -M main

# GitHub에 푸시
git push -u origin main
```

## 3. 인증

GitHub에 푸시할 때 인증이 필요할 수 있습니다:
- Personal Access Token (PAT) 사용 권장
- 또는 GitHub CLI 사용

### Personal Access Token 생성 방법:
1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. "Generate new token" 클릭
3. 필요한 권한 선택 (repo 권한 필요)
4. 토큰 생성 후 복사하여 비밀번호 대신 사용

## 4. 확인

푸시가 완료되면 GitHub 저장소 페이지에서 파일들이 업로드된 것을 확인할 수 있습니다.

---

**참고**: 만약 이미 저장소가 생성되어 있다면, 위의 `git remote add origin` 명령어만 실행하면 됩니다.
