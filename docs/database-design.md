# OpsDesk Database Design

## 1. Database
PostgreSQL

## 2. Entities
- Users
- Teams
- Team Members
- Tickets
- Ticket Comments

## 3. Relationships
- One User can create many Tickets.
- One User can be assigned many Tickets.
- One Ticket can have many Comments.
- One User can write many Comments.
- One Team can have many Tickets.
- Users and Teams have a Many-to-Many relationship.

## 4. Keys
Document the primary and foreign keys
for every entity.

## 5. Normalization
Explain 1NF, 2NF and 3NF.

## 6. Design Decisions
Explain why we separated Users,
Tickets, Teams and Comments.

## 7. Team Members

Team membership will use a Many-to-Many
relationship between Users and Teams through
an explicit TeamMember model.

Additional fields:
- role
- joined_at

This allows us to store membership-specific
information while using Django ORM relationships.

## 8. Ticket Comments Indexing

A composite database index will be created
on (ticket, created_at).

Purpose:
- Efficiently retrieve comments for a ticket.
- Support chronological comment ordering.
- Improve performance as comment volume grows.