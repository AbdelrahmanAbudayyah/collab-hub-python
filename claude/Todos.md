✅ Slice 0 — Project Foundation (minimal, unblock dev)
 ✅ Monorepo setup, Git init
 ✅ Docker Compose for MySQL (port 3307, caching_sha2_password)
 ✅ Spring Boot scaffold (basic app runs)
 ✅ Next.js scaffold (basic app runs)
 ✅ Axios client + base URL config
 ✅ Global error handler + ApiResponse format
 ✅ CORS configuration in Spring Boot (allow frontend origin)
 ✅ shadcn/ui initialized

✅ Slice 0.5 — Welcome Page
 ✅ Landing page with hero ("Build projects together"), nav bar (Log in / Sign up), CTAs (Browse Projects / Get Started), footer
 ✅ shadcn/ui Button component added

✅ Slice 1 — Auth: Register (end-to-end)
 ✅ User entity + Flyway migration (V2__create_app_user.sql)
 ✅ AuthService.register() + BCrypt strength 12
 ✅ POST /auth/register with validation
 ✅ RegisterForm UI + Zod validation + success redirect
 ✅ Tested: register, duplicate email (409), validation errors

✅ Slice 2 — Auth: Login & Session (end-to-end)
 ✅ JwtService (HS384 via HMAC-SHA key), JwtAuthFilter, SecurityConfig
 ✅ POST /auth/login (access token + httpOnly refresh cookie)
 ✅ POST /auth/refresh (token rotation with SHA-256 hashing, UUID for uniqueness)
 ✅ POST /auth/logout (revoke refresh token, clear cookie)
 ✅ RefreshToken entity + V3 migration
 ✅ LoginForm UI + AuthContext + Axios 401 interceptor
 ✅ ProtectedRoute + middleware.ts + Navbar auth state + logout
 ✅ Tested: login, refresh rotation, old token rejected, logout, protected routes

✅ Slice 3 — User Profile (end-to-end)
 ✅ Skill entity + V4 migration (skill + user_skill tables, ~33 seeded skills)
 ✅ SkillCategory enum, SkillRepository, SkillService, SkillController (GET /skills grouped)
 ✅ User entity updated with @ManyToMany skills relationship
 ✅ UserService + UserController (GET/PUT /users/me, GET /users/{id}, PUT /users/me/skills)
 ✅ UpdateProfileRequest + UpdateSkillsRequest DTOs with validation
 ✅ UserResponse expanded with all profile fields + skills + custom skills JSON parsing
 ✅ FileStorageService (uploads to local filesystem, validates 2MB + JPEG/PNG/WebP)
 ✅ POST /users/me/profile-pic endpoint
 ✅ WebConfig serves /uploads/** as static resources
 ✅ Frontend types (user.ts, skill.ts), API modules (users.ts, skills.ts)
 ✅ profileSchema Zod validator (regex for URLs, Zod 4 compatible)
 ✅ Schools dataset (~30 US universities in lib/data/schools.ts)
 ✅ SkillSelector component (checkbox pills grouped by category)
 ✅ CustomSkillInput component (tag input: type + Enter, X to remove)
 ✅ ProfilePicUpload component (instant preview via createObjectURL)
 ✅ Profile edit page (/profile) with React Hook Form + all components
 ✅ Public profile page (/users/[userId]) with skills badges, links, bio
 ✅ Navbar updated with clickable avatar + name → /profile
 ✅ AuthContext: added refreshUser() for navbar updates after profile edits
 ✅ Badge shadcn component installed
 ✅ Tested: backend compiles, V4 migration runs, GET /skills works, frontend builds

✅ Slice 4 — Project Creation (end-to-end)
Backend
 ✅ V5 migration (project, project_skill, project_task, project_member tables)
 ✅ ProjectStatus + ProjectVisibility enums
 ✅ Project entity (@ManyToOne owner, @ManyToMany skills, @OneToMany tasks/members with cascade)
 ✅ ProjectTask entity + ProjectMember entity
 ✅ ProjectRepository, ProjectTaskRepository, ProjectMemberRepository
 ✅ CreateProjectRequest + TaskRequest DTOs with Jakarta validation (@Valid nested)
 ✅ ProjectResponse + ProjectTaskResponse + ProjectMemberResponse with from() factories
 ✅ ProjectService.createProject() — owner auto-added as member with role "Owner"
 ✅ ProjectController POST /projects (201 CREATED)
Frontend
 ✅ TypeScript types (project.ts: Project, ProjectTask, ProjectMember, CreateProjectData)
 ✅ API module (projects.ts: createProject)
 ✅ Zod schemas (projectBasicsSchema, taskSchema) in validators.ts
 ✅ Multi-step create wizard (/projects/create) — Basics → Tech Stack → Tasks
 ✅ Reuses SkillSelector + CustomSkillInput from profile
 ✅ "Create Project" link added to Navbar
Test
 ✅ Backend compiles, V5 migration runs, Hibernate schema validates
 ✅ Project created with skills, tasks, custom skills — all saved correctly
 ✅ Owner appears in members with role "Owner"
 ✅ Validation: missing title → 400, team size < 2 → 400, unauthenticated → 401
 ✅ Frontend builds, /projects/create route registered

✅ Slice 5 — Project Browse & Detail
Backend
 ✅ GET /projects (search + filters: q, skillIds, status, page, size)
 ✅ Offset pagination (page, size, totalElements, totalPages)
 ✅ ProjectSpecification + FULLTEXT search
 ✅ GET /projects/{id}
 ✅ GET /projects/{id}/members
 ✅ PUT /projects/{id} (owner updates project — fully editable)
 ✅ DELETE /projects/{id} (owner deletes project — hard delete)
 ✅ ForbiddenException + handler (403 for non-owner)
 ✅ UpdateProjectRequest DTO with partial update pattern
Frontend
 ✅ Browse projects page (grid of cards)
 ✅ ProjectFilters sidebar + "Apply Filters" button
 ✅ Filter state in URL params (shareable)
 ✅ Pagination controls
 ✅ Project detail page (team: avatar + name + role, clickable)
 ✅ Inline edit for owner (title, description, status, team size, GitHub URL)
 ✅ Delete project button (for owner, with confirmation)
 ✅ Guest access: show title + description + skills; hide team, tasks, GitHub; prompt login
 ✅ ProjectCard component, Browse link in Navbar
 ✅ Frontend builds successfully
Test
 Search works
 Filters apply correctly
 Pagination works
 Detail page loads
 Guest sees limited preview
 Owner can edit project
 Owner can delete project (hard delete, data removed)

✅ Slice 6 — Membership & Join Requests
Backend
 ✅ V6 migration (join_request + project_interest tables)
 ✅ JoinRequest entity + JoinRequestStatus enum
 ✅ ProjectInterest entity + ProjectInterestId composite key
 ✅ JoinRequestRepository + ProjectInterestRepository
 ✅ JoinRequestRequest, ReviewJoinRequest, JoinRequestResponse DTOs
 ✅ JoinRequestService (create, list pending, approve/reject, leave, remove, bookmark, status check)
 ✅ JoinRequestController (all endpoints)
 ✅ ProjectMemberRepository: existsByProjectIdAndUserId, findByProjectIdAndUserId, countByProjectId
 ✅ Validation: can't join own project, can't join if already member, can't join full team, can't duplicate pending request
Frontend
 ✅ JoinRequest + MembershipStatus TypeScript types
 ✅ API module: createJoinRequest, getPendingJoinRequests, reviewJoinRequest, leaveProject, removeMember, getMembershipStatus, addInterest, removeInterest
 ✅ JoinRequestButton component (contextual: Join / Pending / Member / Leave)
 ✅ Project detail page: bookmark toggle, join/leave button, owner approve/reject panel, owner remove member
 ✅ Bookmark toggle on detail page (skipped on ProjectCard to avoid N+1 — will use in dashboard)
Test
 Join flow works end-to-end
 Bookmark persists
 Owner can remove a member
 Can't join a full team (rejected with error)
 Can't send duplicate pending request
 Leaving a project removes membership

✅ Slice 7 — Dashboard & Notifications
Backend
 ✅ V7 migration (notification table with recipient_id, type, title, body, reference_id/type, is_read)
 ✅ NotificationType enum (JOIN_REQUEST_RECEIVED, APPROVED, REJECTED, MEMBER_LEFT, REMOVED, PROJECT_UPDATED)
 ✅ Notification entity + NotificationRepository + NotificationResponse DTO
 ✅ NotificationService (create notifications on join/approve/reject/leave/remove events)
 ✅ NotificationController (GET /notifications paginated, GET /unread-count, PUT /{id}/read, PUT /read-all)
 ✅ Dashboard endpoints: GET /projects/me/owned, /me/joined, /me/interested
 ✅ ProjectRepository: findByOwnerId, findJoinedProjects (JPQL join on members)
 ✅ ProjectService dashboard methods using ProjectInterestRepository for bookmarked projects
 ✅ Wired NotificationService into JoinRequestService (calls notify* methods at each event)
Frontend
 ✅ AppNotification type + notifications.ts API module (getNotifications, getUnreadCount, markAsRead, markAllAsRead)
 ✅ Dashboard API functions in projects.ts (getMyOwnedProjects, getMyJoinedProjects, getMyInterestedProjects)
 ✅ NotificationBell component (Bell icon with unread badge, dropdown with 5 recent, polls every 60s, click to navigate + mark read)
 ✅ NotificationBell added to Navbar between Dashboard link and profile avatar
 ✅ Dashboard page (/dashboard) with 3 tabs (Owned/Joined/Interested), TanStack Query data fetching
 ✅ Pending join requests section in Owned tab (flat list across all owned projects with approve/reject buttons)
Test
 ✅ Backend compiles, V7 migration runs successfully
 ✅ All notification endpoints tested: JOIN_REQUEST_RECEIVED, APPROVED, MEMBER_LEFT fire correctly
 ✅ Dashboard endpoints return correct project lists by relationship
 ✅ Unread count increments/decrements properly, mark-read and mark-all-read work
 ✅ Frontend builds successfully with no errors

✅ Slice 8 — Home Page & Discovery (enhance existing welcome page)
 ✅ Replace static hero with dynamic content (latest recruiting projects)
 ✅ Browse by school section (6 featured universities)
 ✅ Popular stacks section (8 tech badges with search links)
 ✅ Loading states + empty states for featured projects
 ✅ Frontend builds successfully

✅ Slice 9 — Polish & Quality
Frontend
 ✅ Created reusable Skeleton component
 ✅ Added ProjectCardSkeleton for project cards
 ✅ Added ProjectDetailSkeleton for detail page
 ✅ Enhanced loading states in browse, detail, and dashboard pages
 ✅ Empty states already implemented (dashboard, browse, notifications)
 ✅ Created ErrorBoundary component with fallback UI and "Try again" button
 ✅ Responsive design already works (Tailwind responsive classes used throughout)
Backend
 ✅ Created sample ProjectServiceTest with 5 unit tests (all passing)
 ✅ Demonstrates mocking patterns with Mockito
 ✅ Tests getProjectById, deleteProject, and ownership validation
Note
 ✅ Frontend builds successfully with no errors
 ✅ Backend tests compile and run successfully
 Additional tests can be added as needed following the established patterns
