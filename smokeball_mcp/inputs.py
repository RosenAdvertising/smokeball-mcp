"""Shared input descriptions and constraints for Smokeball tools."""

from typing import Annotated, Literal

from pydantic import BeforeValidator, Field

from .client import DEFAULT_LIMIT, MAX_LIMIT

ListLimit = Annotated[
    int,
    Field(
        ge=1,
        le=MAX_LIMIT,
        description=f"Records per page. Default {DEFAULT_LIMIT}, maximum {MAX_LIMIT}.",
    ),
]
ListOffset = Annotated[
    int,
    Field(
        ge=0,
        description="Records to skip. Start at zero and advance by the number returned.",
    ),
]
MatterId = Annotated[str, Field(description="Matter ID from list_matters.")]
StaffId = Annotated[str, Field(description="Staff ID from search_staff.")]
MappingId = Annotated[str, Field(description="Mapping ID from get_firm_user_mappings.")]
UserId = Annotated[
    str, Field(description="User ID from the firm's user mappings or invitation.")
]
ContactId = Annotated[str, Field(description="Contact ID from list_contacts.")]
RelationId = Annotated[
    str, Field(description="Relation ID from get_contact_relations.")
]
TagId = Annotated[
    str, Field(description="Tag ID from the tags on this contact or matter.")
]
MatterTypeId = Annotated[
    str, Field(description="Matter type ID from list_matter_types.")
]
StageId = Annotated[str, Field(description="Stage ID from get_stage_set.")]
LeadId = Annotated[str, Field(description="Lead ID from list_leads.")]
StageSetId = Annotated[str, Field(description="Stage set ID from list_stage_sets.")]
RoleId = Annotated[str, Field(description="Role ID from get_roles_on_matter.")]
RelationshipId = Annotated[
    str, Field(description="Relationship ID from get_relationships_on_matter.")
]
TaskId = Annotated[
    str,
    Field(description="Task ID from list_tasks or the portal task creation result."),
]
SubtaskId = Annotated[str, Field(description="Subtask ID from get_subtasks.")]
DocumentId = Annotated[str, Field(description="Document ID from get_task_documents.")]
FileId = Annotated[str, Field(description="File ID from list_files_on_matter.")]
EventId = Annotated[str, Field(description="Event ID from list_events.")]
ReminderId = Annotated[str, Field(description="Reminder ID from get_event_reminders.")]
MemoId = Annotated[str, Field(description="Memo ID from list_memos_on_matter.")]
FeeId = Annotated[str, Field(description="Fee ID from list_fees.")]
ActivityCodeId = Annotated[
    str, Field(description="Activity code ID from list_activity_codes.")
]
ExpenseId = Annotated[str, Field(description="Expense ID from list_expenses.")]
InvoiceId = Annotated[str, Field(description="Invoice ID from list_invoices.")]
AccountId = Annotated[str, Field(description="Account ID from list_bank_accounts.")]
TransactionId = Annotated[
    str, Field(description="Transaction ID from list_transactions for this account.")
]
FolderId = Annotated[
    str,
    Field(
        description="Folder ID from get_root_folder_contents or get_folder_contents."
    ),
]
VersionId = Annotated[str, Field(description="File version ID from get_file_history.")]
ReferralTypeId = Annotated[
    str, Field(description="Referral type ID from list_referral_types.")
]
GroupId = Annotated[
    str, Field(description="Authorization group ID from list_authorization_groups.")
]
NotificationId = Annotated[
    str, Field(description="Notification ID from create_notification.")
]
PluginId = Annotated[str, Field(description="Plugin ID from list_plugins.")]
SubscriptionId = Annotated[
    str,
    Field(
        description="Subscription ID from the corresponding webhook or plugin subscription list."
    ),
]
DesignId = Annotated[str, Field(description="Design ID from list_layout_designs.")]
LayoutId = Annotated[
    str, Field(description="Layout instance ID from list_layouts_on_matter.")
]
ItemId = Annotated[str, Field(description="Matter item ID from list_matter_items.")]


def _lowercase(value):
    return value.lower() if isinstance(value, str) else value


ContactType = Annotated[
    Literal["person", "company"],
    BeforeValidator(_lowercase),
    Field(description="Contact category."),
]
BillingType = Annotated[
    Literal["Hourly", "Fixed", "Contingency", ""],
    Field(description="Fee arrangement. Omit to preserve the current type."),
]
ReminderType = Annotated[
    Literal["Notification", "Email"], Field(description="Reminder delivery method.")
]
Date = Annotated[str, Field(description="Calendar date in YYYY-MM-DD format.")]
EventTime = Annotated[
    str,
    Field(description="ISO 8601 timestamp with YYYY-MM-DD date, time and UTC offset."),
]
Destination = Annotated[
    str, Field(description="Public HTTPS URL on a host approved by the administrator.")
]
Amount = Annotated[
    float,
    Field(description="Amount in the account or matter currency, in major units."),
]
Rate = Annotated[
    float,
    Field(description="Billing rate in the matter currency. Zero omits the field."),
]
Minutes = Annotated[int, Field(description="Time spent in minutes.")]
Notes = Annotated[str, Field(description="Notes to store on the record.")]
Description = Annotated[str, Field(description="Description to store on the record.")]
Name = Annotated[str, Field(description="Display name for the record.")]
Title = Annotated[str, Field(description="Title shown to the recipient.")]
Message = Annotated[str, Field(description="Text shown to the recipient.")]
Email = Annotated[str, Field(description="Email address for this record.")]
FirstName = Annotated[str, Field(description="Given name.")]
LastName = Annotated[str, Field(description="Family name.")]
Phone = Annotated[str, Field(description="Contact telephone number.")]
Role = Annotated[str, Field(description="Role name configured in the firm.")]
Status = Annotated[str, Field(description="Status configured for this record type.")]
RelationType = Annotated[
    str, Field(description="Relationship type configured in the firm.")
]
# Keep the string interface and case-insensitive input of existing clients.
_Boolean = Annotated[Literal["true", "false"], BeforeValidator(_lowercase)]
_OptionalBoolean = Annotated[Literal["true", "false", ""], BeforeValidator(_lowercase)]
_BILLABLE_DESCRIPTION = (
    "Set to 'true' for billable work or 'false' for nonbillable work."
)
Billable = Annotated[_Boolean, Field(description=_BILLABLE_DESCRIPTION)]
OptionalBillable = Annotated[_OptionalBoolean, Field(description=_BILLABLE_DESCRIPTION)]
Billed = Annotated[
    _OptionalBoolean,
    Field(description="Set to 'true' if already invoiced or 'false' otherwise."),
]
Completed = Annotated[
    _OptionalBoolean,
    Field(description="Set to 'true' for complete or 'false' for open."),
]
Active = Annotated[
    _OptionalBoolean,
    Field(description="Set to 'true' to enable or 'false' to pause delivery."),
]
Content = Annotated[str, Field(description="Body of the memo.")]
Subject = Annotated[str, Field(description="Subject of the memo.")]
Location = Annotated[str, Field(description="Place where the event occurs.")]
MinutesBefore = Annotated[
    int, Field(description="Minutes before the event to deliver the reminder.")
]
Code = Annotated[str, Field(description="Activity code shown on billing entries.")]
Reason = Annotated[str, Field(description="Reason to record for this action.")]
Reference = Annotated[
    str, Field(description="Policy reference from Smokeball authorization settings.")
]
Permissions = Annotated[
    str,
    Field(
        description="Comma-separated permission names from the firm's authorization settings."
    ),
]
