-- Enable UUID generation
create extension if not exists "uuid-ossp";

-- ============================================================
-- PROJECTS
-- Top-level entity. Everything is scoped under a project.
-- ============================================================
create table projects (
    id          uuid primary key default uuid_generate_v4(),
    name        text not null,
    description text,
    created_at  timestamptz not null default now(),
    updated_at  timestamptz not null default now()
);

-- ============================================================
-- BRIEFS
-- Each project has one brief that captures the project's
-- purpose, goals, audience, references, and constraints.
-- ============================================================
create table briefs (
    id              uuid primary key default uuid_generate_v4(),
    project_id      uuid not null references projects(id) on delete cascade,
    title           text not null,
    description     text,
    goals           jsonb default '[]'::jsonb,
    target_audience text,
    reference_links jsonb default '[]'::jsonb,
    constraints     text,
    status          text not null default 'draft',  -- draft | active | completed
    created_at      timestamptz not null default now(),
    updated_at      timestamptz not null default now(),
    unique(project_id)  -- one brief per project
);

-- ============================================================
-- CONVERSATIONS
-- A project can have many chat conversations.
-- ============================================================
create table conversations (
    id          uuid primary key default uuid_generate_v4(),
    project_id  uuid not null references projects(id) on delete cascade,
    title       text not null default 'New Conversation',
    created_at  timestamptz not null default now()
);

-- ============================================================
-- MESSAGES
-- Individual messages within a conversation.
-- Stores role (user/assistant), content, and any tool calls.
-- ============================================================
create table messages (
    id              uuid primary key default uuid_generate_v4(),
    conversation_id uuid not null references conversations(id) on delete cascade,
    role            text not null,  -- 'user' or 'assistant'
    content         text not null,
    tool_calls      jsonb,          -- stores tool use details if any
    created_at      timestamptz not null default now()
);

-- ============================================================
-- IMAGES
-- Generated images linked to a project.
-- Stores the generation prompt, URL, and optional analysis.
-- ============================================================
create table images (
    id          uuid primary key default uuid_generate_v4(),
    project_id  uuid not null references projects(id) on delete cascade,
    prompt      text not null,
    image_url   text not null,
    analysis    text,
    created_at  timestamptz not null default now()
);

-- ============================================================
-- MEMORY
-- Per-project key-value memory store used by Claude.
-- Categories help organize memory (e.g. "brief", "decisions",
-- "research", "general").
-- ============================================================
create table memory (
    id          uuid primary key default uuid_generate_v4(),
    project_id  uuid not null references projects(id) on delete cascade,
    key         text not null,
    value       text not null,
    category    text not null default 'general',
    created_at  timestamptz not null default now(),
    updated_at  timestamptz not null default now(),
    unique(project_id, key)  -- one value per key per project
);

-- ============================================================
-- AGENT_JOBS
-- Tracks background agent execution status.
-- ============================================================
create table agent_jobs (
    id          uuid primary key default uuid_generate_v4(),
    project_id  uuid not null references projects(id) on delete cascade,
    status      text not null default 'pending',  -- pending | running | completed | failed
    result      text,
    created_at  timestamptz not null default now(),
    updated_at  timestamptz not null default now()
);

-- ============================================================
-- INDEXES
-- ============================================================
create index idx_briefs_project on briefs(project_id);
create index idx_conversations_project on conversations(project_id);
create index idx_messages_conversation on messages(conversation_id);
create index idx_messages_created on messages(created_at);
create index idx_images_project on images(project_id);
create index idx_memory_project on memory(project_id);
create index idx_memory_category on memory(project_id, category);
create index idx_agent_jobs_project on agent_jobs(project_id);
create index idx_agent_jobs_status on agent_jobs(status);

-- ============================================================
-- AUTO-UPDATE updated_at TRIGGER
-- ============================================================
create or replace function update_updated_at()
returns trigger as $$
begin
    new.updated_at = now();
    return new;
end;
$$ language plpgsql;

create trigger projects_updated_at before update on projects
    for each row execute function update_updated_at();
create trigger briefs_updated_at before update on briefs
    for each row execute function update_updated_at();
create trigger memory_updated_at before update on memory
    for each row execute function update_updated_at();
create trigger agent_jobs_updated_at before update on agent_jobs
    for each row execute function update_updated_at();
