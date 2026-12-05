# Gold Fragment

One complete API specification section at delivery quality. Match this form exactly: the same subsection order, the same table columns, the same density, the same register. A model imitates a finished artifact far better than it follows a rule list. When authoring any API section, reproduce this shape and swap the subject.

Form only. The subject is an illustrative order gateway; never lift its codes, fields or values into another document. The giftWrap row models how an unconfirmed value is handled: the cell stays without an invented value and points to the open item that names the confirming document.

---

## 7.3 CreateOrder

### 7.3.1 Message structure

Direction: Client to Gateway, synchronous request. Transport: HTTPS with mutual TLS. Payload: signed XML. Confidentiality: the PaymentToken element is encrypted to the Gateway public key; no intermediary handles it in clear. Idempotency: msgId unique per originating request; a repeat msgId returns the first OrderAccepted without re-processing.

### 7.3.2 Business rules

BR-01: The Gateway shall accept CreateOrder only from a client whose orgId is active in the partner registry.
BR-02: PaymentToken shall be encrypted to the Gateway key identified by keyIndex; a keyIndex not in the active key list is rejected with ORD-04.
BR-03: The order total shall equal the sum of item lines; a mismatch is rejected with ORD-02.
BR-04: The request is valid only within 120 seconds of ts; a later request returns ORD-05.

### 7.3.3 Field table

| Name | Type | Length | Format | M/O/C | Validation |
|---|---|---|---|---|---|
| ver | String | 3 | Fixed | M | Must equal 1.0 |
| msgId | String | 35 | Alphanumeric | M | Unique per request; idempotency key |
| keyIndex | Numeric | 2 | Integer | M | Must reference an active Gateway key; else ORD-04 |
| ts | DateTime | 25 | ISO 8601 with offset | M | Within 120 seconds of receipt; else ORD-05 |
| orderId | String | 35 | Alphanumeric | M | Unique per client |
| amount | Decimal | 12,2 | Numeric | M | Equals the sum of item lines; else ORD-02 |
| giftWrap | String | 1 | Enumerated | C | Present when the channel supports gifting; values per OI-03 |
| PaymentToken | String | 344 | Base64 (RSA-OAEP) | M | Decrypts to a valid single-use token |
| Sign | String | Variable | XML digital signature | M | Verifies against the client's registered key; failure rejects the message unprocessed |

### 7.3.4 Error handling and response codes

| Response code | Description | Actor raising | Handling |
|---|---|---|---|
| ORD-00 | Success | Gateway | Proceed to fulfilment |
| ORD-02 | Amount mismatch | Gateway | Terminal; client corrects and resubmits with a new msgId |
| ORD-04 | Unknown keyIndex | Gateway | Terminal; client refreshes the key list, operator alert |
| ORD-05 | Request expired | Gateway | Retry once with a fresh ts; then terminal |

### 7.3.5 Sample payload

```xml
<CreateOrder>
  <Header ver="1.0" msgId="CLNT20260713100002001" keyIndex="03" ts="2026-07-13T10:00:02+00:00" orgId="CLIENT01"/>
  <Order orderId="ORD7F3A9C21E4" amount="1200.00" currency="EUR">
    <Item sku="SKU-001" qty="2" price="600.00"/>
    <PaymentToken>Q2lwaGVydGV4dEJhc2U2NFJTQU9BRVBlbmNvZGVkdmFsdWU=</PaymentToken>
  </Order>
  <Sign>[XML digital signature]</Sign>
</CreateOrder>
```

### 7.3.6 Reconciliation

Trigger: end-of-day settlement file. Matching keys: orderId plus msgId against the Gateway order ledger. Cut-off: 23:30 UTC. A CreateOrder with no paired OrderAccepted enters the exception queue for next-day manual clearance; an ORD-05 expiry is expected attrition, not an exception.

---

Matching row, which lives in the document's single Open Items table, not in 7.3:

| ID | Open item | Owner | Effect until closed |
|---|---|---|---|
| OI-03 | giftWrap enumerated values are not defined in the channel specification | Channel team | giftWrap values left blank in 7.3.3; samples omit the element |

---

## Form notes (delete when authoring)

- Six subsections, always in this order, even when one is one line.
- Field table columns fixed: Name | Type | Length | Format | M/O/C | Validation. A seventh Source column only in working drafts or on request.
- One row per payload element, in payload order; no row for an element the payload lacks unless it is conditional (C) and its condition is stated.
- Business rules and error codes are numbered and cross-referenced (BR-02 names ORD-04; the error table lists ORD-04).
- Every error row states the actor raising it and whether handling is retry, terminal or manual.
- The sample parses and its ids correlate with the other samples in the document. Encrypted fields carry a plausible Base64 value, not the word "encrypted".
- An unconfirmed real value is never invented and never tagged as unverified in the deliverable: the cell stays empty of the value, names the open item, and the Open Items table names the confirming document and the owner.
