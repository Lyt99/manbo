# Feature Specification: Luhmann Zettelkasten Web App

**Feature Branch**: `001-app`
**Created**: 2026-03-05
**Status**: Draft
**Input**: User description: "制作一个以卢曼卡片盒为核心的网页app，包括卡片的创建删除更新、卡片与卡片之间建立联系，以及能够随机浏览卡多个卡片的功能。卡片的展示包括列表展示，以及可以通过关系图展示卡片以及卡片之间的联系。后端不要使用数据库，使用文件系统来保存卡片以及建立联系。"

## Clarifications

### Session 2026-03-06

- Q: How are users identified/authenticated in this multi-user team app? → A: Pre-configured user list; admin sets up user accounts, users pick from the list at login (no password).
- Q: Who can create and remove links between cards? → A: Any user can create a link between any two cards, but only the link creator can remove it.
- Q: Can comment authors edit or delete their own comments? → A: Authors can delete their own comments, but cannot edit them.
- Q: What scope does the graph view show in a multi-user context? → A: All cards from all users by default, with optional filtering by owner.
- Q: What format is used for card body content? → A: Markdown with live preview.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create and Manage Cards (Priority: P1)

As a knowledge worker, I want to create, edit, and delete Zettelkasten cards so that I can capture and maintain my atomic notes over time.

When I open the app, I see an option to create a new card. I provide a title and body content for my note. The card is saved and appears in my card list. Later, I can open the card, edit its content, or delete it if it's no longer needed.

**Why this priority**: Card CRUD is the foundational capability. Without the ability to create and manage cards, no other feature has meaning. This is the core of the Zettelkasten system.

**Independent Test**: Can be fully tested by creating a card, verifying it appears in the list, editing its content, confirming the changes persist, and deleting it to confirm removal. Delivers basic note-taking value on its own.

**Acceptance Scenarios**:

1. **Given** the app is open, **When** the user clicks "New Card" and fills in a title and body, **Then** a new card is created and visible in the card list.
2. **Given** an existing card, **When** the user opens it and edits the title or body, **Then** the changes are saved and reflected when the card is viewed again.
3. **Given** an existing card, **When** the user chooses to delete it, **Then** the card is removed from the list and all connections involving that card are also removed.
4. **Given** the user creates a card, **When** they provide only a title without body content, **Then** the card is still created successfully (body is optional).

---

### User Story 2 - Link Cards Together (Priority: P2)

As a knowledge worker, I want to establish bidirectional connections between related cards so that I can build a web of interconnected ideas, following the Zettelkasten linking principle.

From any card, I can choose to link it to another card. I can search or browse existing cards to select the target. Once linked, both cards show their connection to each other. I can also remove a link if the connection is no longer relevant.

**Why this priority**: Linking is what distinguishes a Zettelkasten from a simple note list. Without connections, the system is just a flat collection of notes. This is the second most critical capability.

**Independent Test**: Can be tested by creating two cards, linking them, verifying the link appears on both cards, and then removing the link to confirm it's gone from both sides.

**Acceptance Scenarios**:

1. **Given** two existing cards, **When** the user links Card A to Card B, **Then** both Card A and Card B display their connection to each other.
2. **Given** two linked cards, **When** the user removes the link from either card, **Then** the connection is removed from both cards.
3. **Given** a card with multiple links, **When** the user views the card, **Then** all linked cards are listed and each link is navigable (clicking a linked card opens it).
4. **Given** a card, **When** the user initiates linking, **Then** they can search existing cards by title to find the target card.

---

### User Story 3 - Browse Cards in List View (Priority: P3)

As a knowledge worker, I want to browse all my cards in a list view so that I can quickly scan, search, and find specific notes.

The list view shows all cards with their titles. I can scroll through the list, and optionally search or filter cards by keyword. Clicking a card in the list opens it for viewing or editing.

**Why this priority**: A list view is the most straightforward way to navigate the card collection and is essential for everyday use.

**Independent Test**: Can be tested by creating several cards and verifying they all appear in the list, that the list is scrollable, and that clicking a card opens it.

**Acceptance Scenarios**:

1. **Given** multiple cards exist, **When** the user opens the list view, **Then** all cards are displayed with their titles, sorted by most recently modified.
2. **Given** the list view is open, **When** the user clicks on a card, **Then** the card opens for viewing and editing.
3. **Given** the list view with many cards, **When** the user types a search keyword, **Then** only cards whose title or body contain the keyword are shown.

---

### User Story 4 - Visualize Card Relationships as a Graph (Priority: P4)

As a knowledge worker, I want to see my cards and their connections as an interactive graph so that I can discover patterns, clusters, and unexpected relationships in my knowledge network.

The graph view shows each card as a node and each link as an edge. I can zoom, pan, and interact with the graph. Clicking a node opens the corresponding card. The graph layout adjusts automatically to show relationships clearly.

**Why this priority**: The graph visualization is a distinctive and powerful feature of a Zettelkasten app, but it depends on cards and links existing first.

**Independent Test**: Can be tested by creating several cards with links, opening the graph view, verifying nodes and edges appear correctly, and clicking a node to open the card.

**Acceptance Scenarios**:

1. **Given** cards with established links, **When** the user opens the graph view, **Then** each card appears as a node and each link as an edge between nodes.
2. **Given** the graph view is open, **When** the user clicks on a node, **Then** the corresponding card opens for viewing.
3. **Given** the graph view is open, **When** the user zooms or pans, **Then** the graph responds smoothly.
4. **Given** a card with no links, **When** the user opens the graph view, **Then** the card still appears as an isolated node.

---

### User Story 5 - Random Card Browsing (Priority: P5)

As a knowledge worker, I want to randomly browse multiple cards so that I can rediscover forgotten notes and spark new connections between ideas, following the serendipity principle of the Zettelkasten method.

The user activates a "random browse" feature that presents a set of randomly selected cards. The user can refresh to get a new random set, or click on any card to open it.

**Why this priority**: Random browsing is a valuable but supplementary feature that enhances the Zettelkasten experience. It adds serendipity but is not essential for core functionality.

**Independent Test**: Can be tested by creating 10+ cards, activating random browse, verifying a random subset is displayed, refreshing to confirm different cards appear, and clicking a card to open it.

**Acceptance Scenarios**:

1. **Given** multiple cards exist (at least more than the display count), **When** the user activates random browse, **Then** a set of randomly selected cards is displayed.
2. **Given** the random browse view, **When** the user clicks "refresh" or "shuffle", **Then** a new random selection of cards is presented.
3. **Given** the random browse view, **When** the user clicks on a card, **Then** that card opens for viewing.
4. **Given** fewer cards exist than the display count, **When** the user activates random browse, **Then** all existing cards are displayed.

---

### Edge Cases

- What happens when the user tries to link a card to itself? The system should prevent self-linking and show an appropriate message.
- What happens when the user deletes a card that has links to other cards? All links involving the deleted card are automatically removed.
- What happens when the user tries to create a card with a duplicate title? The system should allow it, since cards are identified by unique IDs, not titles.
- What happens when there are no cards yet? The list view and graph view show an empty state with guidance on how to create the first card.
- What happens when a card's title or body contains very long text? The display should handle long content gracefully with scrolling or truncation as appropriate.
- What happens when two users try to link the same pair of cards that are already linked? The system should prevent duplicate links and inform the user.
- What happens when the file system storage encounters a write error? The system should display a user-friendly error message and not lose the user's unsaved changes.
- What happens when a user tries to edit or delete another user's card? The system should hide or disable edit/delete controls for cards the user does not own.
- What happens when a user tries to remove a link they did not create? The system should hide or disable the remove option for links the user did not create.
- What happens when an admin removes a user who owns cards? The cards and comments by that user remain in the system but can no longer be edited (orphaned cards).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow users to create a new card with a title and optional body content in Markdown format, with a live preview of the rendered Markdown during editing.
- **FR-002**: System MUST allow the card owner to edit the title and body of their own card. Other users MUST NOT be able to edit a card they do not own.
- **FR-003**: System MUST allow the card owner to delete their own card, which also removes all links and comments associated with that card. Other users MUST NOT be able to delete a card they do not own.
- **FR-004**: System MUST assign a unique identifier to each card upon creation.
- **FR-005**: System MUST allow any authenticated user to create a bidirectional link between any two different cards. The link records who created it.
- **FR-006**: System MUST prevent duplicate links between the same pair of cards.
- **FR-007**: System MUST prevent a card from being linked to itself.
- **FR-008**: System MUST allow only the link creator to remove a link between two cards, updating both sides. Other users MUST NOT be able to remove links they did not create.
- **FR-009**: System MUST display all cards from all users in a scrollable list view, sorted by most recently modified. Each card shows its owner.
- **FR-010**: System MUST provide a search/filter capability in the list view that matches against card titles and body content.
- **FR-011**: System MUST display all cards from all users and their connections in an interactive graph view with nodes (cards) and edges (links) by default.
- **FR-011a**: The graph view and list view MUST provide an optional filter to show only cards belonging to a specific user.
- **FR-012**: The graph view MUST support zoom and pan interactions.
- **FR-013**: Clicking a node in the graph view MUST navigate to the corresponding card.
- **FR-014**: System MUST provide a random browse feature that displays a set of randomly selected cards.
- **FR-015**: The random browse feature MUST allow users to refresh/shuffle to get a new random selection.
- **FR-016**: System MUST persist all card data and links to the file system (no database).
- **FR-017**: When viewing a card, the system MUST display a list of all cards linked to it, with each link navigable.
- **FR-018**: System MUST record the creation date and last modified date for each card.
- **FR-019**: System MUST display an appropriate empty state when no cards exist, with guidance to create the first card.
- **FR-020**: System MUST provide a pre-configured user list managed by an admin. Users select their identity from this list to log in (no password required).
- **FR-021**: Each card MUST be associated with an owner (the user who created it). The owner's identity is displayed on the card.
- **FR-022**: Only the card owner MUST be able to edit or delete their own card. The system MUST prevent other users from modifying or deleting cards they do not own.
- **FR-023**: Any authenticated user MUST be able to add a comment to any card, regardless of card ownership.
- **FR-024**: Comments on a card MUST display the author's name and creation date.
- **FR-025**: System MUST allow an admin to add or remove users from the pre-configured user list.
- **FR-026**: Comments MUST NOT be editable after posting. The system MUST NOT provide an edit function for comments.
- **FR-027**: Only the comment author MUST be able to delete their own comment. Other users MUST NOT be able to delete comments they did not author.

### Key Entities

- **User**: A team member who interacts with the shared Zettelkasten. Attributes: unique username, display name. Pre-configured by an admin.
- **Card (Zettel)**: An atomic note in the Zettelkasten. Attributes: unique identifier, title, body content, owner (the user who created it), creation date, last modified date. Only the owner can edit or delete the card.
- **Link (Connection)**: A bidirectional relationship between two cards. Represents a conceptual connection between two ideas. A link always connects exactly two distinct cards. Attributes: unique identifier, creator (the user who established the link), the two connected cards, creation date. Only the link creator can remove the link.
- **Comment**: A remark added by any user to any card. Attributes: unique identifier, author, content, creation date. Comments cannot be edited after posting. Only the comment author can delete their own comment.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can create a new card in under 30 seconds from opening the app.
- **SC-002**: Users can find and open any existing card within 10 seconds using list search.
- **SC-003**: Users can establish a link between two cards in under 15 seconds.
- **SC-004**: The graph view renders and becomes interactive within 3 seconds for a collection of up to 500 cards.
- **SC-005**: Random browse returns a new set of cards within 1 second of clicking refresh.
- **SC-006**: 90% of first-time users can create a card, link it, and view the graph without external guidance.
- **SC-007**: All card and link data persists correctly across app restarts with zero data loss.
- **SC-008**: The system supports at least 1,000 cards with links without noticeable performance degradation in any view.

## Assumptions

- This is a multi-user team application with a shared Zettelkasten. Users are pre-configured by an admin and select their identity from a list at login (no password).
- Each card belongs to the user who created it. Only the card owner can edit or delete their card. Any user can add comments to any card.
- An admin pre-configures the user list before team members use the app.
- The app runs locally (accessed via localhost); no deployment to a public server is required for MVP.
- Card body content uses Markdown format with a live preview panel during editing.
- The random browse feature displays 5 cards at a time by default.
- The file system storage uses the local machine's file system where the server runs.
- No import/export functionality is required for MVP.
- No tagging or categorization system is required for MVP (the Zettelkasten philosophy relies on links rather than categories).
