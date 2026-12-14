<!-- File UUID: 1f3c61f7-0d5c-4e63-b2e9-4a7c3f0d1e58 -->
# Upload to attach (1f3c61 · v1 · 2026-12-14)

```
Browser        1.2 dashboard upload route     2.2 ocpfs export        3.2 guest TUI gateway
  | POST file-upload  |                             |                         |
  |------------------>| publish_staged_upload       |                         |
  |                   | ocpfs_uploads.publish ----->| <profile>/<hex>-<name>  |
  |<------------------| receipt + ocpfs ref         |                         |
  | file.attach(receipt) ---------------------------------------------------->|
  |                   |                             |<-- resolve(ref): path,  |
  |                   |                             |    size, sha256 checks  |
  |                   |                             |    copy to attachments/ |
  |<--------------------------------------------------------------------- ok  |
```
