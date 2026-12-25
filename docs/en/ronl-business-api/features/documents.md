---
component: RONL Business API
---

# Documents

A case can carry documents held in an external system rather than inside the platform itself. This page describes how that external document material is reached. A case's own record, by contrast, is the variables its running process instance has accumulated — described in [Processes](processes.md) and [Tasks](tasks.md).

---

## Referencing an external document store

A process can carry, among its own variables, a reference to a workspace in an external document-management system — the same way it carries any other variable accumulated as the process runs. That reference is what ties a case to the documents held for it externally: the platform itself stores the pointer, not the documents.

---

## Documents in a document-management integration

One integration pattern manages documents the way a records-management system does: a workspace is created (or reused if one already exists) to hold a case's documents, a document is uploaded into it with descriptive metadata such as its name and the responsible department, and from there a document can be listed, profiled, retrieved by version, or deleted. Every version of a document is addressable on its own, so a later upload does not replace what came before it — it adds a new version alongside it.

### As whom the document system sees a call

The document-management integration distinguishes two identities:

- **A person** — a caseworker or admin who signed in with their organisation account, or, on the routes for a case's linked documents, someone holding an Infra-board role — works in the document system **as themselves**: the platform opens a session with that person's own identity, so the document system enforces and records that person's rights. No shared password is involved.
- **The service account** serves registered machine clients and background archiving, such as a process step that files a document or the archiving of a signed document.

Every data response says which one acted (`actingAs: "user"` or `"service"`). A person is never silently turned into the service account: when the platform cannot act as them, the request is refused with a reason they can act on, such as signing in again.

Background archiving runs as the service account, which can only record itself as the author. The employee who caused the write is therefore recorded at the end of the document's title, as **"<title> — namens <naam> (<e-mail>)"**.

### Documents a task must link

A process can also name documents it does not generate but must know about: a document kept in the
document-management system and linked to the case, possibly with key figures taken from it, or a folder
that must hold a given set of documents. The task that produces such a document lists the case's
workspace, lets a person link an item from it or upload a file into it, and cannot be completed until
everything it needs is linked. A link is written by the platform only after it has checked the case's
organisation, that the task is open and that the person may perform it, and each link is audited. The
person lists, links and uploads as themselves, as above; only the check made when the task is completed,
of whether a linked folder holds its required documents, reads that folder as the service account. The
largest file an upload accepts is set by the platform, and the task's document list reports it. See
[Tasks — Completing](tasks.md#completing) and, for the Infra-board, where the first models to declare
such documents are deployed on the ACC and production engines,
[Documents at a task](../user-guide/infra-board.md#documents-at-a-task).

### A case folder from a template

A tenant can keep a template of the case folder its projects get in the document-management system: a
structure of numbered folders, with the document templates filed in each, kept in numbered versions so a
new version never changes a project that started under an earlier one. At its start a project chooses
the template, a copy of it changed for that project only, or an existing folder by number; the choice is
recorded with the project before its process starts.

When the process step for the case folder runs, the platform looks for the project's case folder — a
workspace first, otherwise an ordinary folder named after the project that holds the numbered main
folders; two folders that both qualify is an error rather than a guess. Where creating folders is
enabled, the platform creates a missing case folder with every subfolder of the chosen structure,
records it on the project as soon as it exists, and continues a half-made one on the next run; where it
is not enabled, the project goes on without a case folder and keeps the chosen structure. The step never
holds the process up. An upload on a task is then filed into the subfolder its document template belongs
to, and at the top level when there is no such subfolder. A refusal for missing rights that the document
system answers with a partial-success status counts as a failure, so a document is never recorded as
filed when it is not. For the Infra-board see
[The case folder template](../user-guide/infra-board.md#the-case-folder-template).

---

## Delivering a document to a recipient

A second integration pattern is for delivery rather than storage: a document is sent to an external recipient — registered first with the identifying and contact details a delivery platform needs — and the delivery is tracked from there. A document that requires a follow-up state, such as confirmation that it was paid, can have that state recorded back through the same integration.

---

## Integration characteristics

Both patterns follow the same shape. Each is reached through its own set of endpoints, gated by authentication like any other protected route — see [Authentication & IAM](authentication-iam.md). Each exposes a status check reporting whether the external system is reachable. And each can run in a **stub mode**, returning realistic fake responses instead of calling the external system at all, so the platform's own behaviour can be exercised without depending on the external system being available.

---

## Related

- [Processes](processes.md) — the process instance whose variables can reference an external document workspace
- [Tasks](tasks.md) — the human step that most often produces or reviews a case's documents
- [Authentication & IAM](authentication-iam.md) — the token validation every document endpoint requires
- [Security & Compliance](security-compliance.md) — where secrets for an external integration are held
