<p align="center"><a href="https://rosenadvertising.com/datalink/?utm_source=github&utm_medium=readme-banner&utm_campaign=smokeball-mcp"><img src="https://image.rosenadvertising.com/datalink/readme-banner-v2.png" alt="DataLink by Rosen Advertising. Ask about hosting." width="100%"></a></p>

# Smokeball MCP server

## What it does

**Which files are on matter `demo-42`?** A Model Context Protocol (MCP) client can ask Smokeball for the first page.

```python
list_files_on_matter(matter_id="demo-42", limit=2, offset=0)
```

A synthetic result shows one file and no further page.

```json
{
  "value": [{ "id": "file-7", "name": "Intake checklist.pdf" }],
  "meta": {
    "returned": 1,
    "requested_limit": 2,
    "has_more": false,
    "next_offset": null
  }
}
```

Law firm staff can use this server to work with records the connected Smokeball account can access.

- Check the client assigned to a matter, its billing terms and its documents.
- Review overdue tasks and unpaid invoices in the firm's time zone.
- Record fees and expenses, update matters and send portal messages.
- Manage staff access, plugins and webhook subscriptions.

## Scope and limits

**189 live tools** (89 read · 73 write · 27 delete · 0 unavailable) · **3 prompts** · **7 resource entries** (6 fixed URIs and 1 schema template).

Smokeball partner API access and the connected user's permissions determine which actions succeed. You can create, update and delete records, send messages and post trust transactions. You can read invoices and obtain download links. Issue new invoices in Smokeball. Archiving a matter changes its state. Unsubscribing from a plugin removes the subscription.

Paged reads default to 50 records and accept up to 200. Start with `offset=0`. Advance by the number returned until a short page or a verified end. A full page without a known total has `has_more` set to `null`. Use `next_offset` to check the next page. Lists without paging arguments return one vendor response. Label incomplete results and totals partial. Matter lists have no status or date filters. Tasks, fees and invoices accept a matter ID. Filter dates and status locally.

The server targets MCP 2026-07-28 with the Python SDK `mcp>=2.3,<3` and supports the older 2025-11-25 handshake. Smokeball may rate-limit requests. The client waits at most 60 seconds in total across up to three rate-limit retries.

## Install

Use Python 3.10 or later and [uv](https://docs.astral.sh/uv/). Ask your Smokeball representative for partner API credentials. Use the source checkout for 0.3.0. The earlier PyPI release, 0.2.0, predates these features.

```bash
git clone https://github.com/RosenAdvertising/smokeball-mcp.git
cd smokeball-mcp
uv sync --locked
uv run --locked smokeball-mcp-setup
```

Choose the firm's region and enter the credentials in the setup wizard. Authorize in your browser. The wizard receives the redirect at `http://127.0.0.1:8768/callback` and saves the tokens in `~/.smokeball-mcp/tokens.json`. Run setup under the same OS account that will start the server.

### Configuration

Use [.env.example](.env.example) as a reference. Setup stores the first four settings. The server reads process values first, then the OS keyring, then `~/.smokeball-mcp/.env`. Set the other options in the server process environment. Keep credentials out of project files.

| Variable                              | Required              | Source and purpose                                                                                     |
| ------------------------------------- | --------------------- | ------------------------------------------------------------------------------------------------------ |
| `SMOKEBALL_CLIENT_ID`                 | Yes                   | OAuth client ID issued by Smokeball.                                                                   |
| `SMOKEBALL_CLIENT_SECRET`             | Yes                   | OAuth client secret issued by Smokeball.                                                               |
| `SMOKEBALL_API_KEY`                   | Yes                   | Smokeball partner key sent in the `x-api-key` header.                                                  |
| `SMOKEBALL_REGION`                    | No                    | Firm location. Use `us` (default), `au` or `uk`. Other values fail at startup.                         |
| `SMOKEBALL_MCP_USE_KEYRING`           | No                    | Local storage choice. Defaults to `1`. Set `0` to use the file fallback.                               |
| `SMOKEBALL_ALLOWED_DESTINATION_HOSTS` | For destination URLs  | Comma-separated hostnames approved by the administrator. Empty by default.                             |
| `SMOKEBALL_MCP_TRANSPORT`             | No                    | Operator choice of `stdio` (default) or `streamable-http`.                                             |
| `SMOKEBALL_MCP_HOST`                  | No                    | HTTP bind address. Defaults to `127.0.0.1`.                                                            |
| `PORT`                                | No                    | HTTP port number. Defaults to `8080`.                                                                  |
| `SMOKEBALL_MCP_ALLOWED_HOSTS`         | For non-loopback HTTP | Administrator-approved Host values including ports, separated by commas.                               |
| `SMOKEBALL_MCP_ALLOWED_ORIGINS`       | No                    | Comma-separated browser origins for non-loopback HTTP. An empty list rejects requests carrying Origin. |

## Connect a client

Replace `/absolute/path/to/smokeball-mcp` with the absolute path of your checkout. Make sure the client can run `uv`. Restart the client after saving changes.

### Claude Desktop

Add this entry to `claude_desktop_config.json` in Claude Desktop's developer settings.

```json
{
  "mcpServers": {
    "smokeball": {
      "command": "uv",
      "args": [
        "run",
        "--locked",
        "--directory",
        "/absolute/path/to/smokeball-mcp",
        "smokeball-mcp"
      ]
    }
  }
}
```

### Claude Code

Run this command in a terminal.

```bash
claude mcp add --transport stdio smokeball -- uv run --locked --directory "/absolute/path/to/smokeball-mcp" smokeball-mcp
```

### Cursor

Add the server in `.cursor/mcp.json`.

```json
{
  "mcpServers": {
    "smokeball": {
      "command": "uv",
      "args": [
        "run",
        "--locked",
        "--directory",
        "/absolute/path/to/smokeball-mcp",
        "smokeball-mcp"
      ]
    }
  }
}
```

### Codex

Add the following to `~/.codex/config.toml`.

```toml
[mcp_servers.smokeball]
command = "uv"
args = ["run", "--locked", "--directory", "/absolute/path/to/smokeball-mcp", "smokeball-mcp"]
```

## Verify

From the checkout, run the verification command after setup.

```bash
uv run --locked smokeball-mcp-verify
```

Verification contacts Smokeball. It checks credentials, reads the firm profile and requests up to five matters. Success ends with `All checks passed. smokeball-mcp is ready.`

## Tools

The table groups operations by area. **Read** leaves records unchanged. **Write** includes updates, financial posts and outbound messages. **Delete** includes removal of links and subscriptions.

<!-- BEGIN TOOLS -->

| Tool                                  | Area                | Effect | Purpose                                                                       |
| ------------------------------------- | ------------------- | ------ | ----------------------------------------------------------------------------- |
| `get_firm`                            | Firm                | Read   | Get this firm's profile and settings.                                         |
| `update_firm`                         | Firm                | Write  | Update firm profile fields.                                                   |
| `get_firm_user_mappings`              | Firm                | Read   | List user mappings for this firm.                                             |
| `get_firm_user_mapping`               | Firm                | Read   | Get a specific firm user mapping by ID.                                       |
| `update_firm_user_mapping`            | Firm                | Write  | Update a firm user mapping (link a staff member to a system user).            |
| `delete_firm_user_mapping`            | Firm                | Delete | Delete a firm user mapping by ID.                                             |
| `search_staff`                        | Staff               | Read   | Search one page of staff members.                                             |
| `get_staff_member`                    | Staff               | Read   | Get a staff member by ID.                                                     |
| `create_staff_member`                 | Staff               | Write  | Create a new staff member.                                                    |
| `update_staff_member`                 | Staff               | Write  | Update a staff member's details.                                              |
| `delete_staff_member`                 | Staff               | Delete | Delete a staff member by ID.                                                  |
| `get_user`                            | Users               | Read   | Get a user by ID.                                                             |
| `create_user`                         | Users               | Write  | Invite a new user to the firm.                                                |
| `remove_user`                         | Users               | Delete | Remove a user from the firm.                                                  |
| `resend_user_invitation`              | Users               | Write  | Resend an invitation email to a user.                                         |
| `list_contacts`                       | Contacts            | Read   | List one page of contacts with offset pagination.                             |
| `get_contact`                         | Contacts            | Read   | Get a contact by ID.                                                          |
| `create_contact`                      | Contacts            | Write  | Create a contact.                                                             |
| `update_contact`                      | Contacts            | Write  | Update a contact's details.                                                   |
| `delete_contact`                      | Contacts            | Delete | Delete a contact by ID.                                                       |
| `get_contact_relations`               | Contacts            | Read   | Get relationships for a contact.                                              |
| `get_contact_relation`                | Contacts            | Read   | Get a specific relationship for a contact.                                    |
| `create_contact_relation`             | Contacts            | Write  | Create a relationship between two contacts.                                   |
| `update_contact_relation`             | Contacts            | Write  | Update a contact relationship type.                                           |
| `delete_contact_relation`             | Contacts            | Delete | Delete a relationship from a contact.                                         |
| `get_contact_tags`                    | Contacts            | Read   | Get tags on a contact.                                                        |
| `add_contact_tags`                    | Contacts            | Write  | Add tags to a contact.                                                        |
| `remove_contact_tags`                 | Contacts            | Delete | Remove a tag from a contact.                                                  |
| `list_matters`                        | Matters             | Read   | List one page of matters with offset pagination.                              |
| `get_matter`                          | Matters             | Read   | Get a matter by ID.                                                           |
| `create_matter`                       | Matters             | Write  | Create a matter.                                                              |
| `update_matter`                       | Matters             | Write  | Update a matter's name, status, or description.                               |
| `patch_matter`                        | Matters             | Write  | Partially update a matter status or stage (PATCH).                            |
| `delete_matter`                       | Matters             | Delete | Delete a matter by ID.                                                        |
| `get_matter_billing_configuration`    | Matters             | Read   | Get billing configuration for a matter.                                       |
| `update_matter_billing_configuration` | Matters             | Write  | Update billing configuration for a matter.                                    |
| `get_matter_tags`                     | Matters             | Read   | Get tags on a matter.                                                         |
| `add_matter_tags`                     | Matters             | Write  | Add tags to a matter.                                                         |
| `remove_matter_tags`                  | Matters             | Delete | Remove a tag from a matter.                                                   |
| `list_leads`                          | Leads               | Read   | List one page of leads.                                                       |
| `get_lead`                            | Leads               | Read   | Get a lead by ID.                                                             |
| `create_lead`                         | Leads               | Write  | Create a lead as a matter marked for intake.                                  |
| `update_lead`                         | Leads               | Write  | Update a lead's status or notes.                                              |
| `patch_lead`                          | Leads               | Write  | Partially update a lead status or assignment (PATCH).                         |
| `delete_lead`                         | Leads               | Delete | Delete a lead by ID.                                                          |
| `list_matter_types`                   | Matter types        | Read   | List one page of matter types configured for this firm.                       |
| `get_matter_type`                     | Matter types        | Read   | Get a matter type by ID.                                                      |
| `list_matter_type_categories`         | Matter types        | Read   | List matter type categories.                                                  |
| `list_stage_sets`                     | Stages              | Read   | List stage sets (workflow stage groups).                                      |
| `get_stage_set`                       | Stages              | Read   | Get a specific stage set by ID.                                               |
| `get_stage_in_set`                    | Stages              | Read   | Get a specific stage within a stage set.                                      |
| `list_matter_stage_mappings`          | Stages              | Read   | List matter-to-stage mappings.                                                |
| `get_matter_stage`                    | Stages              | Read   | Get the current stage of a matter.                                            |
| `get_roles_on_matter`                 | Roles               | Read   | List roles assigned to a matter.                                              |
| `get_role_on_matter`                  | Roles               | Read   | Get a specific role on a matter.                                              |
| `add_role_to_matter`                  | Roles               | Write  | Add a role to a matter.                                                       |
| `update_role_on_matter`               | Roles               | Write  | Update a role on a matter.                                                    |
| `remove_role_from_matter`             | Roles               | Delete | Remove a role from a matter.                                                  |
| `get_relationships_on_matter`         | Relationships       | Read   | Get contact relationships on a matter.                                        |
| `get_relationship_on_role`            | Relationships       | Read   | Get the contact relationship for a specific role on a matter.                 |
| `add_relationship_to_role`            | Relationships       | Write  | Add a contact relationship to a role on a matter.                             |
| `update_relationship`                 | Relationships       | Write  | Update a contact relationship on a matter role.                               |
| `remove_relationship_from_role`       | Relationships       | Delete | Remove a contact relationship from a role on a matter.                        |
| `list_tasks`                          | Tasks               | Read   | List one page of tasks.                                                       |
| `get_task`                            | Tasks               | Read   | Get a task by ID.                                                             |
| `create_task`                         | Tasks               | Write  | Create a task.                                                                |
| `update_task`                         | Tasks               | Write  | Update a task.                                                                |
| `delete_task`                         | Tasks               | Delete | Delete a task by ID.                                                          |
| `get_subtasks`                        | Tasks               | Read   | Get subtasks for a task.                                                      |
| `get_subtask`                         | Tasks               | Read   | Get a specific subtask.                                                       |
| `create_subtask`                      | Tasks               | Write  | Create a subtask under a task.                                                |
| `update_subtask`                      | Tasks               | Write  | Update a subtask.                                                             |
| `delete_subtask`                      | Tasks               | Delete | Delete a subtask.                                                             |
| `get_task_documents`                  | Tasks               | Read   | Get documents attached to a task.                                             |
| `get_task_document`                   | Tasks               | Read   | Get a specific document attached to a task.                                   |
| `create_task_document`                | Tasks               | Write  | Attach a file to a task.                                                      |
| `delete_task_document`                | Tasks               | Delete | Remove a document attachment from a task.                                     |
| `list_events`                         | Events              | Read   | List one page of calendar events.                                             |
| `get_event`                           | Events              | Read   | Get a calendar event by ID.                                                   |
| `create_event`                        | Events              | Write  | Create a calendar event.                                                      |
| `update_event`                        | Events              | Write  | Update a calendar event.                                                      |
| `delete_event`                        | Events              | Delete | Delete a calendar event by ID.                                                |
| `get_event_reminders`                 | Events              | Read   | Get reminders for a calendar event.                                           |
| `create_event_reminder`               | Events              | Write  | Create a reminder for an event.                                               |
| `update_event_reminder`               | Events              | Write  | Update an event reminder's lead time.                                         |
| `delete_event_reminder`               | Events              | Delete | Delete an event reminder.                                                     |
| `list_memos_on_matter`                | Memos               | Read   | List one page of memos (notes) on a matter.                                   |
| `get_memo`                            | Memos               | Read   | Get a memo by ID.                                                             |
| `create_memo`                         | Memos               | Write  | Create a memo (note) on a matter.                                             |
| `update_memo`                         | Memos               | Write  | Update a memo's content or subject.                                           |
| `delete_memo`                         | Memos               | Delete | Delete a memo by ID.                                                          |
| `list_fees`                           | Fees                | Read   | List one page of fee entries (billable time).                                 |
| `get_fee`                             | Fees                | Read   | Get a fee entry by ID.                                                        |
| `create_fee`                          | Fees                | Write  | Create a fee (time entry).                                                    |
| `update_fee`                          | Fees                | Write  | Update a fee entry.                                                           |
| `patch_fee`                           | Fees                | Write  | Set a fee entry's billable or billed state (PATCH).                           |
| `delete_fee`                          | Fees                | Delete | Delete a fee entry by ID.                                                     |
| `list_expenses`                       | Expenses            | Read   | List one page of expense entries.                                             |
| `get_expense`                         | Expenses            | Read   | Get an expense entry by ID.                                                   |
| `create_expense`                      | Expenses            | Write  | Create an expense entry.                                                      |
| `update_expense`                      | Expenses            | Write  | Update an expense entry.                                                      |
| `patch_expense`                       | Expenses            | Write  | Set an expense entry's billable or billed state (PATCH).                      |
| `delete_expense`                      | Expenses            | Delete | Delete an expense entry by ID.                                                |
| `list_invoices`                       | Invoices            | Read   | List one page of invoices.                                                    |
| `get_invoice`                         | Invoices            | Read   | Get an invoice by ID.                                                         |
| `get_invoice_download_url`            | Invoices            | Read   | Get a sensitive, short-lived download URL for an invoice PDF.                 |
| `list_activity_codes`                 | Activity codes      | Read   | List one page of billing activity codes configured for this firm.             |
| `get_activity_code`                   | Activity codes      | Read   | Get an activity code by ID.                                                   |
| `create_activity_code`                | Activity codes      | Write  | Create a billing activity code.                                               |
| `update_activity_code`                | Activity codes      | Write  | Update an activity code.                                                      |
| `delete_activity_code`                | Activity codes      | Delete | Delete an activity code by ID.                                                |
| `list_bank_accounts`                  | Bank accounts       | Read   | List one page of bank accounts (trust, operating) for this firm.              |
| `get_bank_account`                    | Bank accounts       | Read   | Get a bank account by ID.                                                     |
| `get_bank_account_matter_balances`    | Bank accounts       | Read   | Get per-matter balances for a bank account (trust accounting).                |
| `get_protected_bank_account_balance`  | Bank accounts       | Read   | Get the protected (reserved) balance for a bank account.                      |
| `list_transactions`                   | Bank accounts       | Read   | List one page of transactions for a bank account.                             |
| `get_transaction`                     | Bank accounts       | Read   | Get a specific transaction from a bank account.                               |
| `create_transaction`                  | Bank accounts       | Write  | Create a bank account transaction.                                            |
| `create_requisition`                  | Bank accounts       | Write  | Create a trust fund requisition (draw-down request).                          |
| `protect_funds`                       | Bank accounts       | Write  | Protect (reserve) funds in a trust account for a matter.                      |
| `unprotect_funds`                     | Bank accounts       | Write  | Release protected (reserved) funds back to available balance.                 |
| `list_files_on_matter`                | Files               | Read   | List one page of files attached to a matter.                                  |
| `get_file`                            | Files               | Read   | Get file metadata by ID.                                                      |
| `get_file_download_url`               | Files               | Read   | Get a sensitive, short-lived pre-signed download URL for a file.              |
| `get_file_upload_url`                 | Files               | Read   | Get a sensitive, short-lived pre-signed upload URL for a file version.        |
| `get_file_history`                    | Files               | Read   | Get one page of file version history for a matter.                            |
| `add_file_to_matter`                  | Files               | Write  | Register a file on a matter.                                                  |
| `add_files_to_matter_batch`           | Files               | Write  | Add multiple files to a matter in one request.                                |
| `patch_file`                          | Files               | Write  | Update file metadata (name, folder).                                          |
| `delete_file`                         | Files               | Delete | Delete a file by ID.                                                          |
| `create_file_preview_request`         | Files               | Write  | Request generation of a preview (thumbnail/rendition) for a file.             |
| `get_file_preview_info`               | Files               | Read   | Get preview status and a sensitive, short-lived URL for a file.               |
| `get_file_preview_info_by_version`    | Files               | Read   | Get preview information for one version.                                      |
| `get_root_folder_contents`            | Folders             | Read   | Get the root folder contents for a matter.                                    |
| `get_folder_contents`                 | Folders             | Read   | Get the contents of a specific folder on a matter.                            |
| `get_folder_path_hierarchy`           | Folders             | Read   | Get the path from the root to a folder.                                       |
| `get_folder_history`                  | Folders             | Read   | Get one page of folder activity history for a matter.                         |
| `create_folder`                       | Folders             | Write  | Create a folder in a matter.                                                  |
| `update_folder`                       | Folders             | Write  | Rename a folder.                                                              |
| `patch_folder`                        | Folders             | Write  | Move a folder to a different parent.                                          |
| `delete_folder`                       | Folders             | Delete | Delete a folder by ID.                                                        |
| `get_matter_archive`                  | Archive             | Read   | Get archive status and metadata for a matter.                                 |
| `archive_matter`                      | Archive             | Write  | Archive a matter.                                                             |
| `unarchive_matter`                    | Archive             | Write  | Unarchive a matter.                                                           |
| `patch_matter_archive`                | Archive             | Write  | Update archive metadata fields on a matter (PATCH).                           |
| `list_referral_types`                 | Referral types      | Read   | List one page of referral source types configured for this firm.              |
| `get_referral_type`                   | Referral types      | Read   | Get a referral type by ID.                                                    |
| `list_authorization_groups`           | Authorization       | Read   | List authorization groups for this firm.                                      |
| `get_authorization_group`             | Authorization       | Read   | Get an authorization group by ID.                                             |
| `create_authorization_group`          | Authorization       | Write  | Create an authorization group.                                                |
| `update_authorization_group`          | Authorization       | Write  | Update an authorization group.                                                |
| `delete_authorization_group`          | Authorization       | Delete | Delete an authorization group by ID.                                          |
| `get_authorization_policy`            | Authorization       | Read   | Get an authorization policy by reference.                                     |
| `create_authorization_policy`         | Authorization       | Write  | Create an authorization policy.                                               |
| `update_authorization_policy`         | Authorization       | Write  | Update an authorization policy.                                               |
| `get_notification`                    | Notifications       | Read   | Get a notification by ID.                                                     |
| `create_notification`                 | Notifications       | Write  | Send a notification to a user or the firm.                                    |
| `list_plugins`                        | Plugins             | Read   | List available plugins for this firm.                                         |
| `get_plugin`                          | Plugins             | Read   | Get a plugin by ID.                                                           |
| `create_plugin`                       | Plugins             | Write  | Register a plugin at an approved HTTPS destination.                           |
| `update_plugin`                       | Plugins             | Write  | Update a plugin's details.                                                    |
| `delete_plugin`                       | Plugins             | Delete | Delete a plugin by ID.                                                        |
| `list_plugin_subscriptions`           | Plugins             | Read   | List active plugin subscriptions for this firm.                               |
| `get_plugin_subscription`             | Plugins             | Read   | Get a specific plugin subscription by ID.                                     |
| `subscribe_to_plugin`                 | Plugins             | Write  | Subscribe this firm to a plugin.                                              |
| `unsubscribe_from_plugin`             | Plugins             | Delete | Unsubscribe this firm from a plugin.                                          |
| `get_plugin_url`                      | Plugins             | Read   | Get a sensitive plugin launch URL.                                            |
| `create_portal_task`                  | Portal              | Write  | Create a client portal task (visible to client).                              |
| `update_portal_task`                  | Portal              | Write  | Update a client portal task status or title.                                  |
| `send_portal_message`                 | Portal              | Write  | Send a message to a client via the Smokeball client portal.                   |
| `list_layout_designs`                 | Layout designs      | Read   | List layout designs (document templates) available for this firm.             |
| `get_layout_design`                   | Layout designs      | Read   | Get a layout design by ID.                                                    |
| `list_layouts_on_matter`              | Layout matter items | Read   | List layout instances on a matter (document merge records).                   |
| `get_layout_on_matter`                | Layout matter items | Read   | Get a specific layout instance on a matter.                                   |
| `add_layout_to_matter`                | Layout matter items | Write  | Add a layout design instance to a matter for document generation.             |
| `add_contact_to_layout`               | Layout matter items | Write  | Add a contact to a layout instance (for merge field population).              |
| `get_layout_contacts`                 | Layout matter items | Read   | Get contacts associated with a layout instance.                               |
| `merge_layout`                        | Layout matter items | Write  | Execute a layout merge (generate the document from template + matter data).   |
| `remove_layout_from_matter`           | Layout matter items | Delete | Remove a layout instance from a matter.                                       |
| `list_matter_items`                   | Matter items        | Read   | List items (checklist items, workflow steps) on a matter.                     |
| `get_matter_item`                     | Matter items        | Read   | Get a specific item on a matter.                                              |
| `get_search_mapping`                  | Integrated search   | Read   | Get the integrated search field mapping (what fields are indexed for search). |
| `list_webhook_subscriptions`          | Webhooks            | Read   | List active webhook subscriptions.                                            |
| `get_webhook_subscription`            | Webhooks            | Read   | Get a webhook subscription by ID.                                             |
| `create_webhook_subscription`         | Webhooks            | Write  | Create a webhook subscription at an approved HTTPS destination.               |
| `update_webhook_subscription`         | Webhooks            | Write  | Update a webhook subscription URL or active state.                            |
| `delete_webhook_subscription`         | Webhooks            | Delete | Delete a webhook subscription by ID.                                          |
| `list_webhook_event_types`            | Webhooks            | Read   | List available webhook event types.                                           |
| `test_webhook_subscription`           | Webhooks            | Write  | Send a test notification to a webhook subscription endpoint.                  |

<!-- END TOOLS -->

## Prompts

<!-- BEGIN PROMPTS -->

| Prompt            | Required input | Result                                                                                     |
| ----------------- | -------------- | ------------------------------------------------------------------------------------------ |
| `daily_briefing`  | None           | Prioritize open matters, overdue work, outstanding invoices and unbilled fees for the day. |
| `intake_triage`   | `matter_id`    | Check client assignment, tasks, billing terms and documents for a new matter.              |
| `billing_summary` | `matter_id`    | Summarize unbilled fees, expenses and unpaid invoices with coverage for each subtotal.     |

<!-- END PROMPTS -->

## Resources

Only the matter type and activity code resources read from Smokeball. The other references and the schema template use local information.

<!-- BEGIN RESOURCES -->

| Resource                       | Format        | Contents                                                                         |
| ------------------------------ | ------------- | -------------------------------------------------------------------------------- |
| `smokeball://matter_types`     | JSON          | First page of up to 50 matter types. Continue with list_matter_types.            |
| `smokeball://activity_codes`   | JSON          | First page of up to 50 activity codes. Continue with list_activity_codes.        |
| `smokeball://capabilities`     | JSON          | Discover registered tools, effects, paging options, prompts and fixed resources. |
| `smokeball://guide/workflows`  | Markdown      | Look up identifiers, page lists, filter records and review a matter.             |
| `smokeball://reference/safety` | Markdown      | Review authorization, destructive actions, delivery risks and error recovery.    |
| `smokeball://security-notes`   | Markdown      | Compatibility link to the safety and recovery reference.                         |
| `smokeball://schema/{entity}`  | JSON template | Read create and update input schemas by entity, such as matter, contact or task. |

<!-- END RESOURCES -->

## Safety

Each tool declares the standard read-only, destructive, idempotent and open-world hints. A write can overwrite data. Check the intended firm, matter, recipient and amount before sending messages or posting funds. Deletes can be permanent. Configure client approvals and use an account with only the required permissions. Treat text returned by Smokeball as untrusted data.

### HTTP mode

**Anyone who can reach this unauthenticated endpoint can run write and delete tools with the connected account's permissions.** Keep the loopback default. Remote access requires an authenticated front end with TLS. Host and Origin checks protect against DNS rebinding and do not authenticate callers.

```bash
SMOKEBALL_MCP_TRANSPORT=streamable-http PORT=8080 uv run --locked smokeball-mcp
```

Connect to `http://127.0.0.1:8080/mcp`. Modern requests are stateless. For non-loopback binds set the accepted Host values, such as `mcp.example.com:8080`, and any browser origins. Configure timeouts for long-lived event streams.

### Approved destination URLs

For webhook and plugin creation or updates, `url` must use public HTTPS and an approved host. An exact entry such as `hooks.example.com` allows that host. A leading dot, as in `.integrations.example.com`, includes subdomains. Matching normalizes case, trailing dots and international names. Empty lists, embedded credentials and nonpublic address literals fail before submission. Trust only destinations whose DNS and redirects the firm controls. Smokeball delivers the request later.

## Security and privacy

The client sends selected arguments to the local server, which sends API requests to the firm's Smokeball region. Returned records and temporary links can enter the client conversation. Check the client's retention policy. Keep signed URLs private.

Setup uses the system keyring when available (Keychain, Windows Credential Manager or Linux Secret Service). The file fallback and OAuth token file use private permissions on POSIX and the user's profile protections on Windows. Logs report failure categories, status and retry delays. Tool errors omit vendor response bodies, credential values and request URLs. See [security reporting](SECURITY.md) for private disclosure.

## Troubleshooting

| Symptom                                   | What to check                                                                                                                                  |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `AUTH_FAILED`                             | Check the region and partner credentials. Run setup again and restart the server. The client tries one refresh after an expired authorization. |
| `PERMISSION_DENIED`                       | Ask the firm administrator to check the connected user's role and matter access.                                                               |
| Server missing in a client                | Check the absolute checkout path and the path to `uv`, then restart the client.                                                                |
| `RATE_LIMITED`                            | Wait for the delay in the error. The client uses Retry-After or 10 seconds when the header is unusable.                                        |
| `VALIDATION_ERROR` or `NOT_FOUND`         | Check the named field, look up the ID again and verify the parent matter. For `url`, check the approved hosts.                                 |
| `TIMEOUT` or `UPSTREAM_ERROR`             | Requests time out after 30 seconds. Check whether a write took effect before retrying.                                                         |
| `UNSUPPORTED`                             | Check the available operations and account features.                                                                                           |
| Unexpected token or JSON error on startup | Use stdio and remove any wrapper output on standard output. Only JSON-RPC belongs there.                                                       |
| HTTP startup fails or rejects a request   | Check the transport, numeric port, bind address, accepted hosts and browser origin.                                                            |

## Development

The tests run offline with synthetic records. Run these commands from the checkout.

```bash
uv sync --locked
uv run --locked pytest -q
uv run --locked pytest -q tests/test_gold_standard_contract.py
uv run --locked ruff check smokeball_mcp tests
```

## License

[MIT](LICENSE)

Built and maintained by [Rosen Advertising](https://rosenadvertising.com/).<br>
Ask about hosting with [DataLink](https://rosenadvertising.com/datalink/?utm_source=github&utm_medium=readme-footer&utm_campaign=smokeball-mcp).
