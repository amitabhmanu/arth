# Phase 4 Deployment Preparation

## Overview
This document outlines the deployment preparation checklist for Phase 4 of the ARTH project, including database migrations, rollback plans, environment variables, and deployment procedures.

## Database Migrations

### Migration 005: Phase 4 Tables
**File:** `backend/alembic/versions/005_add_phase4_tables.py`

**Tables Added:**
- `journal_entries` - Journal entry storage
- `reflection_prompts` - Reflection prompt tracking
- `insights` - AI-generated insights
- `pattern_analyses` - Pattern analysis data
- `synthesis_crises` - Synthesis crisis tracking

**Indexes Created:**
- `journal_entries`: `session_id`, `created_at`, `entry_type`, `category`
- `reflection_prompts`: `session_id`, `answered`, `journal_entry_id`
- `insights`: `session_id`, `insight_type`, `generated_at`, `viewed_at`
- `pattern_analyses`: `session_id`, `pattern_type`
- `synthesis_crises`: `session_id`, `crisis_id`, `resolved_at`

**Migration Commands:**
```bash
# Apply migration
alembic upgrade head

# Rollback migration (if needed)
alembic downgrade -1
```

### Pre-Migration Checklist
- [ ] Backup production database
- [ ] Test migration on staging environment
- [ ] Verify all indexes are created correctly
- [ ] Check foreign key constraints
- [ ] Verify JSONB columns work with PostgreSQL version

### Post-Migration Verification
- [ ] Verify all tables exist
- [ ] Verify all indexes are created
- [ ] Test CRUD operations on new tables
- [ ] Verify foreign key relationships
- [ ] Check performance of queries with new indexes

## Rollback Plan

### Database Rollback
1. **If migration fails during deployment:**
   ```bash
   alembic downgrade -1
   ```

2. **If issues discovered post-deployment:**
   - Assess severity of issues
   - If critical, rollback migration immediately
   - If non-critical, plan hotfix deployment

3. **Data Preservation:**
   - Phase 4 tables can be dropped without affecting Phase 1-3 data
   - No foreign key dependencies from Phase 1-3 tables to Phase 4 tables
   - Journal entries, insights, and synthesis crises are additive features

### Application Rollback
1. **Revert to previous version:**
   ```bash
   git checkout <previous-release-tag>
   ```

2. **Restart services:**
   ```bash
   # Backend
   systemctl restart arth-backend
   
   # Frontend (if needed)
   npm run build
   # Deploy previous build
   ```

3. **Verify rollback:**
   - Test Phase 1-3 features still work
   - Verify no Phase 4 endpoints are accessible
   - Check application logs for errors

## Environment Variables

### Backend Environment Variables

#### Required (New for Phase 4)
```bash
# OpenAI API Key (if not already set)
OPENAI_API_KEY=your_openai_api_key_here

# Journal Settings (optional, defaults provided)
JOURNAL_AUTO_ENTRY_ENABLED=true
JOURNAL_REFLECTION_PROMPT_FREQUENCY=5  # Prompts every N dialogue exchanges at level 3+

# Insight Settings (optional)
INSIGHT_GENERATION_ENABLED=true
INSIGHT_GENERATION_INTERVAL=10  # Generate insights every N choices

# Synthesis Settings (optional)
SYNTHESIS_CRISIS_ENABLED=true
SYNTHESIS_MIN_RELATIONSHIP_LEVEL=3  # Minimum relationship level to trigger crisis
```

#### Existing (Verify Still Set)
```bash
DATABASE_URL=postgresql://user:password@host:port/dbname
JWT_SECRET_KEY=your_jwt_secret
JWT_EXPIRATION_HOURS=24
REDIS_URL=redis://host:port  # If using Redis for caching
```

### Frontend Environment Variables

#### Required (New for Phase 4)
```bash
# API Base URL (should already be set)
VITE_API_BASE_URL=http://localhost:8000/api/v1

# Feature Flags (optional, defaults to enabled)
VITE_JOURNAL_ENABLED=true
VITE_INSIGHTS_ENABLED=true
VITE_SYNTHESIS_ENABLED=true
VITE_REASONING_ENABLED=true
```

## Deployment Checklist

### Pre-Deployment
- [ ] All unit tests passing
- [ ] All integration tests passing
- [ ] E2E tests reviewed (may need manual execution)
- [ ] Code review completed
- [ ] Database backup created
- [ ] Staging environment tested
- [ ] Environment variables updated
- [ ] Migration scripts tested on staging
- [ ] Performance benchmarks met
- [ ] Security review completed

### Deployment Steps

1. **Backend Deployment**
   ```bash
   # 1. Pull latest code
   git pull origin main
   
   # 2. Install dependencies
   pip install -r requirements.txt
   
   # 3. Run database migration
   alembic upgrade head
   
   # 4. Restart backend service
   systemctl restart arth-backend
   
   # 5. Verify health endpoint
   curl http://localhost:8000/health
   ```

2. **Frontend Deployment**
   ```bash
   # 1. Pull latest code
   git pull origin main
   
   # 2. Install dependencies
   npm install
   
   # 3. Build production bundle
   npm run build
   
   # 4. Deploy build to web server
   # (method depends on hosting setup)
   
   # 5. Verify frontend loads
   curl http://your-frontend-url/
   ```

3. **Post-Deployment Verification**
   - [ ] Health check endpoint responds
   - [ ] Phase 1-3 features still work
   - [ ] Phase 4 endpoints accessible
   - [ ] Journal entries can be created
   - [ ] Insights can be generated
   - [ ] Synthesis crises can be triggered
   - [ ] Reflection prompts appear
   - [ ] Reasoning analysis works
   - [ ] No errors in application logs
   - [ ] Performance metrics within acceptable range

### Monitoring

#### Key Metrics to Monitor
- API response times (should be < 500ms for most endpoints)
- Database query performance
- LLM API call success rate
- Error rates by endpoint
- User engagement with Phase 4 features

#### Log Monitoring
- Watch for database connection errors
- Monitor LLM API errors
- Check for migration-related errors
- Monitor authentication failures

#### Alerts to Set Up
- High error rate (> 5% of requests)
- Database connection pool exhaustion
- LLM API failures
- Migration failures
- High response times (> 2s)

## Known Issues and Workarounds

### LLM API Rate Limits
- **Issue:** OpenAI API may have rate limits
- **Workaround:** Implement request queuing and retry logic (already implemented)
- **Monitoring:** Track API call frequency and success rate

### Database Performance
- **Issue:** Large journal entry lists may be slow
- **Workaround:** Pagination and indexing already implemented
- **Monitoring:** Track query performance for journal endpoints

### Frontend Bundle Size
- **Issue:** Phase 4 adds new dependencies (Recharts, etc.)
- **Workaround:** Lazy loading implemented for heavy components
- **Monitoring:** Track bundle size and load times

## Rollback Decision Matrix

| Issue Severity | Impact | Action |
|---------------|--------|--------|
| Critical: Data loss or corruption | High | Immediate rollback |
| Critical: Application crashes | High | Immediate rollback |
| High: Feature not working | Medium | Hotfix deployment |
| Medium: Performance degradation | Low | Monitor and optimize |
| Low: Minor UI issues | Low | Schedule fix in next release |

## Support and Contacts

- **Database Issues:** Contact DBA team
- **Application Issues:** Contact development team
- **Infrastructure Issues:** Contact DevOps team
- **LLM API Issues:** Check OpenAI status page

## Post-Deployment Tasks

1. **Within 24 hours:**
   - Monitor error logs
   - Check user feedback
   - Verify all features working
   - Review performance metrics

2. **Within 1 week:**
   - Gather user testing feedback
   - Analyze usage patterns
   - Identify optimization opportunities
   - Plan refinements

3. **Ongoing:**
   - Monitor feature adoption
   - Track user engagement
   - Collect feedback for future improvements
   - Maintain documentation

## Appendix: Migration SQL (Reference)

If manual migration is needed, here's the SQL for reference:

```sql
-- Create journal_entries table
CREATE TABLE journal_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    entry_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}',
    tags JSONB NOT NULL DEFAULT '[]',
    category VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE
);

-- Create indexes
CREATE INDEX idx_journal_entries_session_id ON journal_entries(session_id);
CREATE INDEX idx_journal_entries_created_at ON journal_entries(created_at);
-- ... (other indexes as per migration file)
```

**Note:** Always use Alembic migrations in production. Manual SQL should only be used in emergencies.

