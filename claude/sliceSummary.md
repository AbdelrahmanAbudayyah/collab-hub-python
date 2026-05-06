slice 0 summary: 

Monorepo structure:

backend/ — Spring Boot 3.2.5 (Java 17, Maven)
frontend/ — Next.js 16 (TypeScript, Tailwind CSS, App Router)
docker-compose.yml — MySQL 8.0 on port 3307 (since local MySQL occupies 3306)

Backend includes:

ApiResponse.java — uniform { status, data, message, timestamp } envelope
PagedResponse.java — pagination wrapper
GlobalExceptionHandler.java — handles all exception types with proper HTTP codes
SecurityConfig.java — stateless sessions, BCrypt(12), all routes open for now
CorsConfig.java — allows http://localhost:3000 with credentials
HealthController.java — GET /api/v1/health
Flyway migrations enabled, JWT dependencies ready

Frontend includes:

client.ts — Axios with auth interceptor + 401 refresh/retry
QueryProvider.tsx — TanStack Query setup
Full folder structure for components, lib, types, hooks, context
Verified:

Backend compiles, connects to MySQL, Flyway runs, health endpoint returns 200
CORS preflight responds correctly for localhost:3000
Frontend builds successfully

---

## Slice 3 Summary — User Profile (end-to-end)

### Backend files created/modified:

**New files:**
- `db/migration/V4__create_skill_and_user_skill.sql` — creates `skill` + `user_skill` tables, seeds ~33 skills across 5 categories (LANGUAGE, FRAMEWORK, TOOL, CONCEPT, OTHER)
- `model/entity/Skill.java` — Skill entity with @Enumerated(STRING) category
- `model/enums/SkillCategory.java` — enum: LANGUAGE, FRAMEWORK, TOOL, CONCEPT, OTHER
- `repository/SkillRepository.java` — findByCategoryOrderByNameAsc, findAllByOrderByNameAsc
- `service/SkillService.java` — getAllGroupedByCategory() returns Map<String, List<SkillResponse>>
- `controller/SkillController.java` — GET /api/v1/skills (public, no auth)
- `model/dto/request/UpdateProfileRequest.java` — optional fields with @Size validation + customSkills List<String>
- `model/dto/request/UpdateSkillsRequest.java` — Set<Long> skillIds with @NotNull
- `service/UserService.java` — getCurrentUser, getUserById, updateProfile (null-safe partial update), updateSkills (full replace), updateProfilePicUrl
- `controller/UserController.java` — GET/PUT /users/me, PUT /users/me/skills, POST /users/me/profile-pic, GET /users/{userId}
- `service/FileStorageService.java` — stores files to uploads/ dir, validates type+size, returns URL path
- `config/WebConfig.java` — maps /uploads/** to filesystem for static file serving

**Modified files:**
- `model/entity/User.java` — added @ManyToMany(fetch=LAZY) Set<Skill> skills with @JoinTable("user_skill") + @Builder.Default
- `model/dto/response/UserResponse.java` — expanded with all profile fields, skills list, customSkills JSON parsing via ObjectMapper
- `config/SecurityConfig.java` — already had /skills/**, /uploads/**, GET /users/{id} as permitAll (no changes needed)

### Frontend files created/modified:

**New files:**
- `lib/types/user.ts` — UserProfile, UpdateProfileData, UpdateSkillsData interfaces
- `lib/types/skill.ts` — Skill, SkillCategory, GroupedSkills types
- `lib/api/users.ts` — getCurrentUser, getUserById, updateProfile, updateSkills, uploadProfilePic
- `lib/api/skills.ts` — getSkillsGrouped
- `lib/data/schools.ts` — static array of ~30 US universities
- `components/profile/SkillSelector.tsx` — fetches skills, renders as clickable pills grouped by category, controlled component
- `components/profile/CustomSkillInput.tsx` — tag input (Enter to add, X to remove, Backspace to remove last)
- `components/profile/ProfilePicUpload.tsx` — file upload with instant preview (createObjectURL), validates client-side
- `app/profile/page.tsx` — profile edit form with RHF + Zod, SkillSelector, CustomSkillInput, ProfilePicUpload, school dropdown
- `app/users/[userId]/page.tsx` — public read-only profile with avatar, bio, skills badges, links
- `components/ui/badge.tsx` — shadcn Badge component (newly installed)

**Modified files:**
- `lib/utils/validators.ts` — added profileSchema (uses regex for URL validation, Zod 4 compatible — .url() is deprecated)
- `lib/context/AuthContext.tsx` — added refreshUser() that calls GET /users/me and updates context user data
- `components/layout/Navbar.tsx` — added clickable avatar circle + firstName linking to /profile, imports User icon from lucide-react

### Key patterns established:
- Controlled component pattern for skills (parent owns state, child renders + reports changes)
- Profile pic URL construction: server root + relative path (e.g. http://localhost:8080 + /uploads/profile-pics/uuid.jpg)
- Partial updates: null fields in UpdateProfileRequest mean "don't change"
- Custom skills stored as JSON string in DB, parsed via ObjectMapper in UserResponse.from()
- Dirty checking: no explicit save() needed inside @Transactional methods
- @Transactional(readOnly=true) for read-only methods, plain @Transactional for mutations
- Promise.all for parallel API calls in profile form submit (profile + skills)

### Current Flyway state: V4 (next migration is V5)
### Current SecurityConfig public routes: /auth/**, /health, /skills/**, /uploads/**, GET /projects, GET /projects/{id}, GET /projects/{id}/members, GET /users/{id}

---

## Slice 5 Summary — Project Browse & Detail (end-to-end)

### Backend files created/modified:

**New files:**
- `exception/ForbiddenException.java` — 403 exception for owner-only checks (same RuntimeException pattern as others)
- `model/dto/request/UpdateProjectRequest.java` — partial update DTO (all fields nullable, Jakarta validation)
- `specification/ProjectSpecification.java` — JPA Specification for dynamic filters (skillIds, status, visibility=PUBLIC)
- `repository/ProjectMemberRepository.java` — added `findByProjectId(Long)`

**Modified files:**
- `exception/GlobalExceptionHandler.java` — added ForbiddenException handler → 403 FORBIDDEN
- `repository/ProjectRepository.java` — extends `JpaSpecificationExecutor`, added native `@Query searchByText()` for FULLTEXT
- `service/ProjectService.java` — added: `getProjects()` (search+filter+pagination), `getProjectById()`, `getProjectMembers()`, `updateProject()` (owner-only, partial update with dirty checking), `deleteProject()` (owner-only, hard delete), `findProjectOrThrow()`, `assertOwner()` helpers
- `controller/ProjectController.java` — added: GET /projects (with q, skillIds, status, page, size params), GET /projects/{id}, GET /projects/{id}/members, PUT /projects/{id} (owner), DELETE /projects/{id} (owner)

### Frontend files created/modified:

**New files:**
- `components/projects/ProjectCard.tsx` — card for browse grid (title, description, skills badges, status, owner, team count)
- `app/projects/page.tsx` — browse page with Suspense wrapper, filters sidebar (search, status, skills), URL param state, pagination
- `app/projects/[projectId]/page.tsx` — detail page with guest access (hides team/tasks/GitHub for guests), inline edit mode for owner, delete with confirmation

**Modified files:**
- `lib/types/project.ts` — added `UpdateProjectData`, `ProjectSearchParams` interfaces
- `lib/api/projects.ts` — added: `getProjects()`, `getProjectById()`, `getProjectMembers()`, `updateProject()`, `deleteProject()`
- `components/layout/Navbar.tsx` — added "Browse" link visible to all users (both guests and authenticated)

### Key patterns established:
- Owner-only authorization: checked in service layer via `assertOwner()`, throws `ForbiddenException` → 403
- FULLTEXT search: native @Query in repository (JPA Criteria can't express MATCH...AGAINST)
- JPA Specification for non-FULLTEXT filters (skillIds via join, status equality, visibility=PUBLIC)
- `useSearchParams()` needs `<Suspense>` wrapper in Next.js App Router — split into wrapper + content components
- Filter state in URL search params for shareable/bookmarkable URLs
- Guest access: frontend checks `isAuthenticated` and shows/hides sections; backend returns full data regardless
- Inline edit: same page toggles between view/edit mode with local state, calls PUT on save
- PagedResponse<T> used for paginated endpoints (content, page, size, totalElements, totalPages)

### Current Flyway state: V5 (next migration is V6)
### Current SecurityConfig public routes: /auth/**, /health, /skills/**, /uploads/**, GET /projects, GET /projects/{id}, GET /projects/{id}/members, GET /users/{id}

---

## Slice 6 Summary — Membership & Join Requests

### Backend files created:

**New files:**
- `db/migration/V6__create_join_request_and_project_interest.sql` — creates `join_request` + `project_interest` tables
- `model/enums/JoinRequestStatus.java` — enum: PENDING, APPROVED, REJECTED, CANCELLED
- `model/entity/JoinRequest.java` — entity with @ManyToOne project + user, status, message, reviewedAt
- `model/entity/ProjectInterest.java` — bookmark entity with @IdClass composite key (user, project)
- `model/entity/ProjectInterestId.java` — composite PK class (Serializable, equals/hashCode)
- `repository/JoinRequestRepository.java` — findByProjectIdAndStatus, existsByProjectIdAndUserIdAndStatus
- `repository/ProjectInterestRepository.java` — existsByUserIdAndProjectId, deleteByUserIdAndProjectId, findByUserId
- `model/dto/request/JoinRequestRequest.java` — optional message field with @Size(max=1000)
- `model/dto/request/ReviewJoinRequest.java` — status field with @Pattern(APPROVED|REJECTED)
- `model/dto/response/JoinRequestResponse.java` — includes requester user info, static from() factory
- `service/JoinRequestService.java` — createJoinRequest, getPendingJoinRequests, reviewJoinRequest, leaveProject, removeMember, addInterest, removeInterest, getUserProjectStatus, isInterested
- `controller/JoinRequestController.java` — all endpoints under /api/v1/projects/{projectId}/...

**Modified files:**
- `repository/ProjectMemberRepository.java` — added existsByProjectIdAndUserId, findByProjectIdAndUserId, countByProjectId

### Frontend files created/modified:

**New files:**
- `components/projects/JoinRequestButton.tsx` — contextual button (Join / Pending / Member / Leave) with message input and leave confirmation

**Modified files:**
- `lib/types/project.ts` — added JoinRequest, MembershipStatus interfaces
- `lib/api/projects.ts` — added: createJoinRequest, getPendingJoinRequests, reviewJoinRequest, leaveProject, removeMember, getMembershipStatus, addInterest, removeInterest
- `app/projects/[projectId]/page.tsx` — integrated: bookmark toggle (header), JoinRequestButton, owner's pending join request panel with approve/reject, owner remove member button

### Key patterns established:
- Composite PK with @IdClass for join tables without a surrogate ID (ProjectInterest)
- Membership status endpoint: single API call returns user's relationship + bookmark state
- Idempotent bookmark operations: add/remove don't error if already in desired state
- Contextual button component: renders different UI based on a status prop
- Owner-only operations validated in service layer (assertOwner), not SecurityConfig
- Team full check: countByProjectId vs maxTeamSize, checked both at join request time AND at approval time
- Join request unique constraint: (project_id, user_id, status) — allows re-requesting after rejection

### Current Flyway state: V6 (next migration is V7)
### Current SecurityConfig public routes: /auth/**, /health, /skills/**, /uploads/**, GET /projects, GET /projects/{id}, GET /projects/{id}/members, GET /users/{id} (no changes — all new endpoints require auth)

---

## Slice 7 Summary — Dashboard & Notifications

### Backend files created:

**New files:**
- `db/migration/V7__create_notification_table.sql` — notification table with recipient_id FK, type ENUM, title, body, reference_id/type for polymorphic linking, is_read boolean, composite index (recipient_id, is_read, created_at DESC)
- `model/enums/NotificationType.java` — enum: JOIN_REQUEST_RECEIVED, JOIN_REQUEST_APPROVED, JOIN_REQUEST_REJECTED, MEMBER_LEFT, MEMBER_REMOVED, PROJECT_UPDATED
- `model/entity/Notification.java` — @ManyToOne recipient (User), @Enumerated(STRING) type, @Builder.Default isRead=false, @PrePersist for createdAt
- `repository/NotificationRepository.java` — findByRecipientIdOrderByCreatedAtDesc, countByRecipientIdAndIsReadFalse, @Modifying markAllAsRead JPQL update query
- `model/dto/response/NotificationResponse.java` — all fields from entity, static from() factory
- `service/NotificationService.java` — notify methods (notifyJoinRequestReceived, Approved, Rejected, MemberLeft, MemberRemoved), getNotifications (PagedResponse), getUnreadCount, markAsRead (with ownership check), markAllAsRead
- `controller/NotificationController.java` — GET / (paginated, default size 20), GET /unread-count, PUT /{id}/read, PUT /read-all

**Modified files:**
- `repository/ProjectRepository.java` — added findByOwnerIdOrderByCreatedAtDesc, findJoinedProjects (JPQL: SELECT p FROM Project p JOIN p.members m WHERE m.user.id = :userId AND p.owner.id <> :userId)
- `service/ProjectService.java` — injected ProjectInterestRepository, added getOwnedProjects, getJoinedProjects, getInterestedProjects (dashboard methods)
- `controller/ProjectController.java` — added GET /me/owned, /me/joined, /me/interested endpoints
- `service/JoinRequestService.java` — injected NotificationService, added notification calls in createJoinRequest (notifyJoinRequestReceived), reviewJoinRequest (notifyApproved/Rejected), leaveProject (notifyMemberLeft), removeMember (notifyMemberRemoved)

### Frontend files created:

**New files:**
- `lib/types/notification.ts` — AppNotification interface (named to avoid collision with browser Notification API)
- `lib/api/notifications.ts` — getNotifications, getUnreadCount, markAsRead, markAllAsRead
- `components/layout/NotificationBell.tsx` — Bell icon with red unread badge, polls getUnreadCount every 60s (useEffect + setInterval + cleanup), dropdown with 5 recent notifications, click-outside to close (useRef), clicking notification navigates to /projects/{referenceId} + marks read, "Mark all as read" button, timeAgo formatter (2m, 1h, 3d ago)
- `app/dashboard/page.tsx` — full dashboard implementation with 3 tabs (Owned/Joined/Interested), TanStack Query for data fetching, PendingRequestsSection in Owned tab (fetches pending requests across all owned projects in parallel with Promise.all, flat list with approve/reject buttons), LoadingSkeleton + EmptyState components

**Modified files:**
- `components/layout/Navbar.tsx` — imported NotificationBell, added between Dashboard link and profile avatar
- `lib/api/projects.ts` — added getMyOwnedProjects, getMyJoinedProjects, getMyInterestedProjects

### Key patterns established:
- Notification creation: service method called directly from JoinRequestService at each event (no async queue — simple MVP)
- Polymorphic references: reference_id + reference_type string columns allow notifications to link to any entity type without type-specific FKs
- Polling pattern: useEffect with setInterval for 60s polling + cleanup function to clear interval on unmount
- Click-outside detection: useRef + mousedown event listener + cleanup
- Dashboard data fetching: separate TanStack Query hooks per tab (`queryKey: ["projects", "owned"]` etc.)
- Flat join request list: fetches pending requests for ALL owned projects in parallel, enriches each with projectTitle for display
- PagedResponse pattern: backend returns `{ content, page, size, totalElements, totalPages }`, frontend destructures content for rendering

### Current Flyway state: V7 (next migration is V8)
### Current SecurityConfig public routes: /auth/**, /health, /skills/**, /uploads/**, GET /projects, GET /projects/{id}, GET /projects/{id}/members, GET /users/{id} (no changes — all new Slice 7 endpoints require auth)