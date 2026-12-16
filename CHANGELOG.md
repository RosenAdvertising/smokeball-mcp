# Changelog

## 0.3.0 (unreleased)

- Publish standard MCP effect hints for the existing 189 tools and describe each input. Hosts can distinguish destructive writes, sends and deletes.
- Add capabilities, workflow and safety references and a template for writable fields. Keep the existing resource URIs, including the security notes alias.
- Use matter roles for assignment and billing configuration for terms. Page documents and label incomplete billing totals.
- Return paging metadata alongside vendor fields. A bare list now appears under `value`. The default page for matter types, activity codes and referral types changes from 100 to 50.
- Return safe error codes and next steps. Webhook and plugin validation identifies the `url` field. File and folder names must be individual names. Matter tags accept only documented string fields.
- Document local setup for four clients and optional stateless Streamable HTTP.
