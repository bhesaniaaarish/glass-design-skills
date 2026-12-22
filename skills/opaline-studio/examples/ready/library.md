# The library, open late

| Detail |  |
|---|---|
| Author | Your name |
| Status | For review |
| Version | 1.0 |
| Date | 22 December 2026 |

## Where we stand today

Late hours work. Lockers are tested. The van waits for a driver.

- **Late hours**: Live, Three branches stay open until ten.
  - Since: October
- **Pick-up lockers**: Tested, 40 lockers at two stations, tested for a month.
  - Used by: 612 readers
  - Late returns: Down 18%
- **Book van**: Waiting, The route is ready. The driver is not.
  - Waiting for: One driver

## One morning crate, sorted by branch

Every crate holds 200 books. The desk scans each one once.

- **North**
- **Harbour**
- **Hill**

*Sample figures.*

## Reserve tonight, collect tomorrow

The reader does two things. The rest happens on its own.

```mermaid
sequenceDiagram
  participant A0 as Reader
  participant A1 as App
  participant A2 as Branch
  participant A3 as Locker
  A0->>A1: Reserve before 9 pm
  A1->>A1: Find the nearest copy
  A1->>A2: Pack this
  A2->>A3: Place in door 14
  A3-->>A1: Door closed
  A1-->>A0: Ready, code 4821
  A0->>A3: Open door 14
```

*Sample flow.*

## Keep the desk or add lockers

The same readers, the same books, two ways to hand them over.

|  | Desk only | Desk and lockers |
|---|---|---|
| Hours a day | 10 | 24 |
| Readers a week | 1,900 | 2,600 |
| Wait at the door | 6 minutes | None |
| Staff | As today | As today |

*Sample figures.*

## Three things to decide

1. **Order 80 lockers** Two more stations before spring. (Board, 15 January)

2. **Hire one driver** The school route starts the week after. (Head of service, 1 February)

3. **Keep late hours** Readers up by a third after eight. (Board, Today)
