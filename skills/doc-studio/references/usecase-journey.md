
# Use Case and Journey Author

Produces the document a regulator or steering committee reads to understand a flow: plain-language journey up front, technical mapping annexed. Content rules from tech-doc-author; the visual layer from glass-docs or glass-design.

## Structure
1. Background and objective: the problem in three sentences, who is affected, what the note proposes.
2. Use case definition: actors with roles, trigger, preconditions, main flow as numbered steps, alternate flows, exception flows, postconditions. Every alternate and exception flow rejoins or terminates explicitly.
3. Current-state pain points, one row per pain: Step | Pain | Root cause | Impact (quantified where possible) | Evidence source. Pains map to journey steps, never float free.
4. Proposed user journey, step-by-step table: Step | Persona | Channel | User action | What the system does behind it | Data exchanged | Control applied. Written so a non-technical reader follows it unaided; API names appear only in the annex mapping.
5. Regulator lens, mandatory section: customer consent points, customer protection and liability, grievance and redressal path, limits and thresholds applied, audit trail and data retention, data locality, failure handling from the customer's view (what the customer sees, refund timelines).
6. Benefits and impact: per stakeholder, quantified or labelled qualitative.
7. Annex A: journey-step to API mapping (step number to message names and key fields). Annex B: assumptions and dependencies.

## Exemplar journey row
3 | Customer (feature phone) | SMS | Shares a one-time code with the store | Store system calls VerifyCode and CheckBalance | Code, mobile last 4 | OTP challenge before any debit

## Discipline
Persona language in the journey, system language in the annex, never mixed in one sentence. Every pain point resolved, transferred, or explicitly accepted in the proposed journey. Version header and changelog mandatory.
