# Test Plan

## Backend (pytest + httpx AsyncClient + SQLite in-memory)

### Section 1 — Auth (`tests/test_auth.py`) ✅ 12/12 passed
- ✅ register with valid data returns 201 + access token + sets refresh cookie
- ✅ register with duplicate email returns 409
- ✅ register with short password returns 422
- ✅ register with invalid email returns 422
- ✅ login with valid credentials returns 200 + access token
- ✅ login with wrong password returns 401
- ✅ login with unknown email returns 401
- ✅ refresh with valid cookie returns new access token + rotates cookie
- ✅ refresh with missing cookie returns 401
- ✅ refresh with revoked token returns 401
- ✅ logout clears refresh cookie and revokes token in DB
- ✅ logout is a no-op when cookie is missing

### Section 2 — Users (`tests/test_users.py`) ✅ 10/10 passed
- ✅ GET /users/me returns current user profile
- ✅ GET /users/me without token returns 401
- ✅ GET /users/{id} returns user by id
- ✅ GET /users/{id} for unknown id returns 404
- ✅ PUT /users/me updates allowed fields
- ✅ PUT /users/me with no token returns 401
- ✅ PUT /users/me/skills replaces skill list
- ✅ POST /users/me/profile-pic with valid image saves file and returns updated profile
- ✅ POST /users/me/profile-pic with oversized file returns 400
- ✅ POST /users/me/profile-pic with invalid mime type returns 400

### Section 3 — Skills (`tests/test_skills.py`) ✅ 2/2 passed
- ✅ GET /skills returns skills grouped by category
- ✅ each category key maps to a list of objects with id, name, category

### Section 4 — Projects (`tests/test_projects.py`) ✅ 21/21 passed
- ✅ POST /projects creates project, owner auto-added as Member with role Owner
- ✅ POST /projects without token returns 401
- ✅ GET /projects returns paged list of public projects
- ✅ GET /projects?q=react filters by title/description
- ✅ GET /projects?skill_ids=1,2 filters by skills
- ✅ GET /projects?status=RECRUITING filters by status
- ✅ GET /projects?school=MIT filters by owner school
- ✅ GET /projects/{id} returns full project detail
- ✅ GET /projects/{id} for unknown id returns 404
- ✅ GET /projects/{id}/members returns member list
- ✅ PUT /projects/{id} updates project (owner only)
- ✅ PUT /projects/{id} by non-owner returns 403
- ✅ DELETE /projects/{id} deletes project (owner only)
- ✅ DELETE /projects/{id} by non-owner returns 403
- ✅ GET /projects/me/owned returns only projects owned by current user
- ✅ GET /projects/me/joined returns projects where user is member but not owner
- ✅ GET /projects/me/interested returns bookmarked projects
- ✅ DELETE /projects/{id}/members/me leaves project (non-owner)
- ✅ DELETE /projects/{id}/members/me as owner returns 403
- ✅ DELETE /projects/{id}/members/{userId} removes member (owner only)
- ✅ DELETE /projects/{id}/members/{userId} by non-owner returns 403

### Section 5 — Join Requests (`tests/test_join_requests.py`) ✅ 17/17 passed
- ✅ POST /projects/{id}/join-requests sends request and notifies owner
- ✅ POST /projects/{id}/join-requests when already a member returns 400
- ✅ POST /projects/{id}/join-requests when pending request exists returns 400
- ✅ GET /projects/{id}/join-requests returns list (owner only)
- ✅ GET /projects/{id}/join-requests by non-owner returns 403
- ✅ GET /projects/{id}/membership-status returns NONE for non-member
- ✅ GET /projects/{id}/membership-status returns PENDING after sending request
- ✅ GET /projects/{id}/membership-status returns MEMBER after approval
- ✅ PUT /projects/{id}/join-requests/{reqId} with APPROVED adds user as member + notifies
- ✅ PUT /projects/{id}/join-requests/{reqId} with REJECTED notifies user
- ✅ PUT /projects/{id}/join-requests/{reqId} on already-reviewed request returns 400
- ✅ PUT /projects/{id}/join-requests/{reqId} by non-owner returns 403
- ✅ DELETE /join-requests/{id} cancels pending request
- ✅ DELETE /join-requests/{id} on non-pending request returns 400
- ✅ DELETE /join-requests/{id} by different user returns 403
- ✅ POST /projects/{id}/interest toggles interest on (returns interested: true)
- ✅ POST /projects/{id}/interest again toggles interest off (returns interested: false)

### Section 6 — Notifications (`tests/test_notifications.py`) ✅ 5/5 passed
- ✅ GET /notifications returns list for current user
- ✅ GET /notifications/unread-count returns correct count
- ✅ PUT /notifications/{id}/read marks one notification as read
- ✅ PUT /notifications/read-all marks all as read and count becomes 0
- ✅ PUT /notifications/{id}/read for another user's notification is ignored silently

---

## Frontend (Vitest + @testing-library/react)

### Section 1 — Auth API (`src/__tests__/auth-api.test.ts`) ← already exists, extend it
- refreshToken deduplicates concurrent calls (inflight promise reuse)
- refreshToken clears inflight ref after completion
- register maps firstName/lastName to camelCase body

### Section 2 — Users API (`src/__tests__/users-api.test.ts`)
- getCurrentUser calls GET /users/me and returns data
- getUserById calls GET /users/{id}
- updateProfile calls PUT /users/me with payload
- updateSkills calls PUT /users/me/skills with skill_ids
- uploadProfilePic calls POST /users/me/profile-pic with FormData

### Section 3 — Projects API (`src/__tests__/projects-api.test.ts`)
- createProject calls POST /projects
- getProjects calls GET /projects with correct query params (q, skillIds, status, page, size)
- getProjectById calls GET /projects/{id}
- getProjectMembers calls GET /projects/{id}/members
- updateProject calls PUT /projects/{id}
- deleteProject calls DELETE /projects/{id}
- createJoinRequest calls POST /projects/{id}/join-requests
- reviewJoinRequest calls PUT /projects/{id}/join-requests/{reqId} with status
- leaveProject calls DELETE /projects/{id}/members/me
- removeMember calls DELETE /projects/{id}/members/{userId}
- getMembershipStatus calls GET /projects/{id}/membership-status
- addInterest calls POST /projects/{id}/interest
- removeInterest calls DELETE /projects/{id}/interest
- getMyOwnedProjects calls GET /projects/me/owned
- getMyJoinedProjects calls GET /projects/me/joined
- getMyInterestedProjects calls GET /projects/me/interested

### Section 4 — Notifications API (`src/__tests__/notifications-api.test.ts`)
- getNotifications calls GET /notifications with page/size params
- getUnreadCount calls GET /notifications/unread-count
- markAsRead calls PUT /notifications/{id}/read
- markAllAsRead calls PUT /notifications/read-all

### Section 5 — Skills API (`src/__tests__/skills-api.test.ts`)
- getSkillsGrouped calls GET /skills and returns grouped object

---

## Notes for next session
- Backend tests need these extra deps added to requirements.txt:
  `pytest>=8.0`, `pytest-asyncio>=0.24`, `aiosqlite>=0.20`
- Backend conftest.py needs: async SQLite engine, create_all tables, seed skills, httpx AsyncClient fixture, helper to register+login a user
- Frontend tests already use Vitest + happy-dom, mock pattern established in auth-api.test.ts
- `/api/v1` is the correct base URL (matches frontend client.ts baseURL)