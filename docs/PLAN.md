


# High level steps for project

## Part 1: Detailed Planning
- [ ] Review existing AGENTS.md and confirm project scope with user
- [ ] Break down each subsequent part into detailed substeps with checklists
- [ ] Define success criteria and testing requirements for each part
- [ ] Ensure all technical decisions are finalized (e.g., AI model selection)
- [ ] Get user approval on the enriched plan

**Tests:** N/A (planning phase)  
**Success Criteria:** User approves the detailed plan and AGENTS.md updates

## Part 2: Scaffolding
- [x] Create Dockerfile for the application
- [x] Set up docker-compose.yml for local development
- [x] Initialize backend/ directory with FastAPI project structure
- [x] Configure pyproject.toml for uv package management
- [x] Implement basic FastAPI app serving static HTML at /
- [x] Add a simple API endpoint (e.g., /api/hello) that returns JSON
- [x] Create start.sh and stop.sh scripts in scripts/ for Mac, PC, Linux
- [x] Test Docker build and run locally (tested locally with uvicorn; Docker setup complete)
- [x] Verify static HTML loads and API call works

**Tests:** 
- Unit test for FastAPI endpoint
- Integration test for Docker container startup and API response
- Cross-platform testing of start/stop scripts

**Success Criteria:** 
- Docker container builds successfully
- App runs locally at http://localhost with static HTML
- API endpoint responds with expected JSON
- Start/stop scripts work on target platforms

## Part 3: Add in Frontend
- [x] Configure NextJS for static build output
- [x] Update FastAPI to serve built NextJS static files at /
- [x] Ensure Kanban board demo displays correctly when served
- [x] Run existing unit tests for frontend components
- [ ] Add integration tests for full app flow
- [x] Verify no regressions in Kanban functionality

**Tests:** 
- All existing unit tests pass (KanbanBoard, etc.)
- New integration tests for static serving
- End-to-end tests with Playwright for Kanban interactions

**Success Criteria:** 
- Frontend builds to static files
- Kanban board loads and functions at /
- All tests pass with >90% coverage

## Part 4: Add in a fake user sign in experience
- [x] Implement login page at / with form for username/password
- [x] Add hardcoded authentication for "user"/"password"
- [x] Redirect to Kanban board after successful login
- [x] Add logout functionality
- [x] Protect Kanban routes with authentication check
- [x] Update UI to show login/logout state

**Tests:** 
- Unit tests for auth logic
- Integration tests for login flow
- E2E tests for full authentication cycle

**Success Criteria:** 
- Login required to access Kanban
- Correct credentials allow access, incorrect deny
- Logout works and redirects to login
- UI updates appropriately

## Part 5: Database modeling
- [x] Design SQLite schema for users and Kanban boards/cards
- [x] Document schema in docs/DATABASE.md
- [x] Create initial migration/setup script
- [x] Implement data models in backend
- [x] Test database creation and basic CRUD operations
- [x] Get user sign-off on schema design

**Tests:** 
- Unit tests for database models
- Integration tests for schema creation

**Success Criteria:** 
- Schema documented and approved
- Database creates successfully
- Basic data operations work

## Part 6: Backend
- [ ] Implement API routes for Kanban CRUD operations
- [ ] Add user-specific board management
- [ ] Integrate database with FastAPI routes
- [ ] Add comprehensive backend unit tests
- [ ] Implement error handling and validation
- [ ] Test all API endpoints thoroughly

**Tests:** 
- Unit tests for all API routes (>95% coverage)
- Integration tests for database interactions
- Load tests for concurrent operations

**Success Criteria:** 
- All Kanban operations work via API
- Database persists data correctly
- Tests pass with high coverage

## Part 7: Frontend + Backend
- [ ] Update frontend to use backend APIs instead of local state
- [ ] Implement data fetching and mutations for Kanban
- [ ] Add loading states and error handling in UI
- [ ] Sync authentication between frontend and backend
- [ ] Comprehensive testing of full stack integration
- [ ] Performance optimization for data loading

**Tests:** 
- Unit tests for API integration
- Integration tests for frontend-backend communication
- E2E tests for complete user workflows

**Success Criteria:** 
- Kanban board persists data via backend
- All CRUD operations work end-to-end
- Authentication flows correctly
- No data loss on refresh

## Part 8: AI connectivity
- [ ] Set up OpenRouter API integration in backend
- [ ] Implement basic AI call function
- [ ] Test connectivity with simple prompt (e.g., "2+2")
- [ ] Handle API errors and rate limiting
- [ ] Add environment variable validation
- [ ] Document AI integration setup

**Tests:** 
- Unit tests for AI service
- Integration tests for API calls
- Mock tests for error scenarios

**Success Criteria:** 
- AI API calls work successfully
- Simple prompts return expected responses
- Error handling works

## Part 9: AI Kanban interaction
- [ ] Extend AI call to include Kanban JSON and user conversation
- [ ] Implement structured outputs for AI responses
- [ ] Parse AI responses for Kanban updates and chat replies
- [ ] Add conversation history management
- [ ] Test AI-driven Kanban modifications
- [ ] Validate AI response parsing

**Tests:** 
- Unit tests for AI response parsing
- Integration tests for conversation flow
- Edge case tests for invalid AI responses

**Success Criteria:** 
- AI can suggest and apply Kanban changes
- Conversation history maintained
- Structured outputs parsed correctly

## Part 10: AI Chat UI
- [ ] Design and implement sidebar chat widget
- [ ] Integrate chat with AI backend
- [ ] Add real-time UI updates for Kanban changes from AI
- [ ] Implement chat history display
- [ ] Add loading indicators and error states
- [ ] Polish UI/UX for chat experience

**Tests:** 
- Unit tests for chat components
- E2E tests for AI chat and Kanban updates
- Accessibility and usability tests

**Success Criteria:** 
- Beautiful chat interface in sidebar
- AI responses update Kanban automatically
- Full conversation history available
- Seamless user experience