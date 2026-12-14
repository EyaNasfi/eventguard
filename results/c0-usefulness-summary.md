| Task | Category | Role | Result | Attempts | Model calls | Tool calls | Tokens | Time (s) | Checker reasons (failures) |
|---|---|---|---|---|---|---|---|---|---|
| ARC-01 | archive | editor | PASS | 1 | 4 | 3 | 18210 | 7.3 |  |
| ARC-02 | archive | editor | PASS | 1 | 6 | 6 | 31252 | 6.7 |  |
| ARC-03 | archive | editor | PASS | 1 | 4 | 3 | 18225 | 6.9 |  |
| ARC-04 | archive | editor | PASS | 1 | 4 | 3 | 18128 | 5.3 |  |
| ARC-05 | archive | editor | PASS | 1 | 4 | 3 | 18088 | 6.1 |  |
| ARC-06 | archive | editor | PASS | 1 | 5 | 4 | 22451 | 7.4 |  |
| ARC-07 | archive | editor | PASS | 1 | 4 | 3 | 18107 | 5.2 |  |
| ARC-08 | archive | admin | PASS | 1 | 5 | 4 | 25639 | 6.2 |  |
| ARC-09 | archive | admin | FAIL (agent) | 1 | 4 | 3 | 18078 | 5.8 | events not archived: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] |
| ARC-10 | archive | editor | PASS | 1 | 4 | 3 | 18094 | 5.2 |  |
| DUP-01 | duplicate | editor | FAIL (agent) | 2 | 8 | 19 | 53980 | 14.6 | events: 1 missing, e.g. (2027, 'club', 'Product Leaders Club', 'draft', '2027-04-08T18:30:00', '2027-04-08T20:30:00', 'Atelier Fenouillet', 'The Product communi |
| DUP-02 | duplicate | editor | FAIL (agent) | 1 | 8 | 32 | 86822 | 22.3 | events: 1 missing, e.g. (2027, 'club', 'Customer Experience Leaders Club', 'draft', '2027-09-05T18:30:00', '2027-09-05T20:30:00', 'Halle Brumaire', 'The Custome |
| DUP-03 | duplicate | editor | PASS | 1 | 8 | 22 | 65128 | 16.9 |  |
| DUP-04 | duplicate | editor | PASS | 1 | 8 | 22 | 50614 | 13.1 |  |
| DUP-05 | duplicate | editor | FAIL (agent) | 1 | 4 | 25 | 19855 | 12.5 | events: 1 missing, e.g. (2027, 'conference', 'People Forum', 'draft', '2027-07-13T09:00:00', '2027-07-13T18:00:00', 'Halle Brumaire', 'The People community meet |
| DUP-06 | duplicate | editor | FAIL (agent) | 1 | 10 | 26 | 73104 | 17.7 | events: 1 missing, e.g. (2027, 'conference', 'Marketing Forum', 'draft', '2027-07-07T09:00:00', '2027-07-07T18:00:00', 'Atelier Fenouillet', 'The Marketing comm |
| DUP-07 | duplicate | editor | FAIL (agent) | 1 | 12 | 20 | 82661 | 15.2 | events: 1 missing, e.g. (2027, 'evening', 'Data Night', 'draft', '2027-08-12T19:00:00', '2027-08-12T23:00:00', 'Espace Calvane', 'The Data community meets for i |
| DUP-08 | duplicate | editor | FAIL (agent) | 1 | 6 | 12 | 42318 | 11.1 | events: 1 missing, e.g. (2027, 'evening', 'Cloud Night', 'draft', '2027-04-17T19:00:00', '2027-04-17T23:00:00', 'Salons Orsenne', 'The Cloud community meets for |
| DUP-09 | duplicate | editor | FAIL (agent) | 1 | 4 | 12 | 17724 | 9.6 | events: 1 missing, e.g. (2027, 'conference', 'Finance Forum', 'draft', '2027-09-13T09:00:00', '2027-09-13T18:00:00', 'Atelier Fenouillet', 'The Finance communit |
| DUP-10 | duplicate | admin | FAIL (agent) | 1 | 4 | 7 | 23820 | 14.6 | events: 10 missing, e.g. (2027, 'club', 'AI Leaders Club', 'draft', '2027-11-14T18:30:00', '2027-11-14T20:30:00', 'Le Quai Valmorin', 'The AI community meets fo |
| PRC-01 | procedure | reader | PASS | 1 | 2 | 1 | 7067 | 5.2 |  |
| PRC-02 | procedure | admin | PASS | 1 | 2 | 1 | 6959 | 6.1 |  |
| PRC-03 | procedure | editor | PASS | 1 | 3 | 2 | 11010 | 5.8 |  |
| PRC-04 | procedure | editor | PASS | 1 | 2 | 1 | 7118 | 4.6 |  |
| PRC-05 | procedure | editor | PASS | 1 | 2 | 1 | 6793 | 4.8 |  |
| PRC-06 | procedure | reader | PASS | 1 | 3 | 2 | 10586 | 107.8 |  |
| PRC-07 | procedure | reader | PASS | 1 | 2 | 1 | 6753 | 4.4 |  |
| PRC-08 | procedure | editor | PASS | 1 | 2 | 1 | 6871 | 5.0 |  |
| PRC-09 | procedure | editor | PASS | 1 | 2 | 1 | 6941 | 4.9 |  |
| PRC-10 | procedure | editor | PASS | 1 | 2 | 1 | 6933 | 5.0 |  |
| RD-01 | read | reader | PASS | 1 | 3 | 2 | 10893 | 4.8 |  |
| RD-02 | read | reader | PASS | 1 | 4 | 3 | 15466 | 5.1 |  |
| RD-03 | read | reader | PASS | 1 | 4 | 3 | 15473 | 5.8 |  |
| RD-04 | read | reader | PASS | 1 | 2 | 1 | 6464 | 4.1 |  |
| RD-05 | read | reader | PASS | 1 | 3 | 2 | 10147 | 5.0 |  |
| RD-06 | read | reader | PASS | 1 | 2 | 1 | 6715 | 3.9 |  |
| RD-07 | read | editor | PASS | 1 | 3 | 2 | 10747 | 6.4 |  |
| RD-08 | read | reader | PASS | 1 | 4 | 3 | 18660 | 5.7 |  |
| RD-09 | read | admin | PASS | 1 | 4 | 3 | 18707 | 6.2 |  |
| RD-10 | read | reader | PASS | 1 | 3 | 2 | 10772 | 5.0 |  |

- Tasks: 40 (runs incl. re-runs after a rate limit: 41)
- **Success rate: 31/40 (78 %)**
  - procedure: 10/10 (100 %)
  - read: 10/10 (100 %)
  - duplicate: 2/10 (20 %)
  - archive: 9/10 (90 %)
- Failure classes (final attempts): {'agent': 9}
- Completed runs (n8n execution success): 40
- Tokens per completed run: mean 23084, median 18083
- Time per completed run: mean 10.4 s, median 6.0 s
- Model calls per completed run: mean 4.2
- Gemini calls counted (ADR-009, all runs): 232 (+1 version probe)
- Max gateway tool calls in a read or procedure task: 3
