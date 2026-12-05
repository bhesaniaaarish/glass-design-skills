# Spec Forge

One spec JSON per API specification generates every sample payload, every Ack leg, every field table and the API catalogue, so the classic defect class (unparseable samples, uncorrelated ids, one party under several orgIds, field tables describing elements the payload lacks) cannot be written in the first place. Script: scripts/spec_forge.py. Form example: scripts/forge_example/example_spec.json (names, types and values illustrative only, like gold-fragment.md; never lift them into a deliverable).

## When
Every TSD or API specification with three or more sample payloads, every regeneration of samples after a structure change, and every spec review where samples will be rebuilt rather than patched by hand.

## Authoring the spec
1. Bootstrap from the newest payload source: `python3 spec_forge.py init PAYLOADS.md -o spec.json --tables TSD.md` (TSD.md from pandoc with --wrap=none). init keeps the fullest sample per message, turns ver, ts, msgId, orgId, destinationOrgId, the transaction id and type into tokens, collects orgIds as roles and copies six-column field-table rows by name.
2. Finish by hand from the governing TSD, never from recall: role names and orgIds (the sample values the source gives), one flow per type with steps from, to and replyTo, relay hops as their own steps, elements present only for some types marked `_types="A|B"` (their rows must be C), and every field's type, length, format, M/O/C and validation. A value the source does not give gets `"openItem": "OI-nn"` with the other cells blank; the gate accepts a named gap and rejects a silent one.
3. Tokens: {ver} {ts} {msgId} {txnId} {type} {org} {org:ROLE} {receiverOrg} {api} {echo:STEP.Path@attr} {ack:Path@attr}. Paths name elements by local name from the root, for example Header@msgId, Transaction@id, Result@reqMsgId. A step with `"txnId": "new"` mints its own txn id (an API that carries its own txn id, coupled by another key).
4. Acks: one `ack` template; one Ack per step, from receiver to sender, adjacent parties only; `"ack": false` on a step that carries none. A delivery Ack back to an originator is never modelled.
5. Correlation rules are data: `{"ack": "@reqMsgId", "equals": "Header@msgId"}`, `{"reply": "Transaction@id", "equals": "Transaction@id"}`, `{"reply": "Result@reqMsgId", "equals": "Header@msgId"}`, plus any the TSD defines (a confirmation echoing txn id, refId and ts).

## Build and gate
`python3 spec_forge.py build spec.json --out DIR` writes DIR/forge.md (catalogue, six-column field tables in payload order, samples per type with their Acks in step order, open items referenced), DIR/forge.json for kit builders, and DIR/samples/. Gate, every item a FAIL: template or sample does not parse; unknown role or token; orgId shared by two roles or not belonging to any role; msgId reused; header ver not the spec ver; type not in the API's list; correlation rule broken; element without a field definition or open item; conditional element not marked C; sample value longer than its length or outside its enum or pattern; an API's unconditional elements missing in any type; dash, banned word or unverified tag in field metadata. Then doc_gate.py --api runs on forge.md. Exit 0 only when both are clean.

## Into the document
Field tables and samples are pasted or built from forge.json without retyping; the document's six-subsection form stays per gold-fragment.md; captions and prose follow doc-studio. A change to structure is a change to spec.json and a rebuild, never a hand edit of a sample. Deliver spec.json beside the document when the user asks for sources.
