# Question-Answers Command

**Usage:** `qa` | `questions`

**Description:** Ask Claude to suggest specific questions about the codebase based on your focus area

## Command

Claude, I want to generate workshop questions for the Gan Shmuel codebase. First, ask me which specific aspect I want to focus on:

**Available focus areas:**
1. **Business Logic** - Weight calculation formula, session management, billing rates
2. **Backend Architecture** - Microservices, FastAPI patterns, repository pattern, async/await
3. **Frontend Architecture** - React + TypeScript, TanStack Query, Material-UI, state management
4. **Database Design** - MySQL schemas, relationships, caching with Redis
5. **DevOps & Deployment** - Docker Compose, Terraform, monitoring with Prometheus/Grafana
6. **Integration Patterns** - Service communication, error handling, retry logic
7. **All Areas** - Comprehensive overview covering all aspects

After I choose, generate 5-7 targeted questions that would help workshop participants deeply understand that specific area, including hands-on exploration suggestions and real code examples they should examine.

Use README.md files and Claude.md as needed per service, deep dive to code just on aspectes that you can't know from those files. 