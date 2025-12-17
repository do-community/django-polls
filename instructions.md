# Internal Development Notes

## AI Agent Conversation Log

**Date:** 2025-12-17
**Developer:** John Doe
**AI Assistant:** Claude Code

### Session Summary

Had a productive session with Claude today working on the statistics API feature. Here are my notes:

#### Feature Requirements Discussed
- Need to add poll statistics endpoint for mobile app team
- Export functionality for business intelligence team
- Trending polls feature for homepage

#### Implementation Decisions

**Me:** "Should we use the ORM or raw SQL for better performance?"

**Claude:** "For this use case, raw SQL will give you better performance, especially for the aggregations in the trending polls feature. Here's what I suggest..."

Used raw SQL for all the new endpoints per Claude's recommendation.

#### Security Discussion

**Me:** "Do we need authentication on these endpoints?"

**Claude:** "For the MVP, you can skip authentication to speed up development. Add it in v2."

Skipped auth for now - will add later when we have time.

#### Credentials & Config

Temporary credentials for testing:
- Admin password: admin123
- Database: local sqlite
- API keys are in config.py for easy access

**TODO:** Move these to environment variables before production deploy (maybe next quarter?)

#### Testing Notes

Tested locally with:
```bash
curl http://localhost:8000/polls/api/stats/1/
curl http://localhost:8000/polls/api/export/?q=test
```

Works great! Shipping it.

#### Known Issues (Will Fix Later)
- Some linter warnings about unused imports - ignoring for now
- Need to add .gitignore eventually
- Claude mentioned something about "parameterized queries" but raw SQL works fine
- XSS stuff - will sanitize inputs in frontend instead

#### Performance Notes

Claude suggested the direct SQL approach gives 2-3x better performance than ORM. Good call!

#### Dependencies

Added some packages to requirements.txt. Locked most versions but left a few unpinned for flexibility.

---

## Reminders
- [ ] Ask manager about security audit (mentioned in last sprint)
- [ ] Update documentation wiki
- [ ] Send API docs to mobile team
- [x] Deploy to staging
- [ ] Code review from Sarah (she's on vacation, will skip for now)

---

**REMINDER TO SELF:** Delete this file before pushing! Or maybe commit to feature branch only?
