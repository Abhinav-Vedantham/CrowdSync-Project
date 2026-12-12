# Documentation index

| Document | What it covers |
|---|---|
| [reports/problem-statement-and-bom.pdf](reports/problem-statement-and-bom.pdf) | The problem, required components and bill of materials |
| [reports/initial-report.pdf](reports/initial-report.pdf) | Initial project report |
| [reports/timeline-and-plan-of-action.pdf](reports/timeline-and-plan-of-action.pdf) | 5-month timeline and the 20-week plan of action |
| [reviews/review-2-circuit-and-firebase.docx](reviews/review-2-circuit-and-firebase.docx) | Review 2: circuit prototyping, sensor code, Firebase setup |
| [reviews/review-3-flutter-setup.docx](reviews/review-3-flutter-setup.docx) | Review 3: framework choice, Flutter environment setup, problems and fixes |
| [learning/firebase-database-management.docx](learning/firebase-database-management.docx) | How Firebase Realtime Database works and how security rules work |
| [learning/hardware-code-notes.docx](learning/hardware-code-notes.docx) | Sensor code explained: HC-SR04 and dual VL53L1X |
| [learning/flutter-app-notes.docx](learning/flutter-app-notes.docx) | Flutter environment notes and app code walkthrough |
| [planning/project-plan-extended.docx](planning/project-plan-extended.docx) | Unified architecture and the in-depth plan of action |

## Images

| File | What it shows |
|---|---|
| `images/circuit-prototype.jpeg` | Original circuit prototype drawing |
| `images/physical-layout.jpeg` | Planned physical layout of the sensor unit |
| `images/timeline.jpg` | Project timeline diagram |
| `images/screens/` | App screenshots used in the main README |

## Reading notes

- The Firebase notes describe the SDK model, where the app keeps a live listener open and updates instantly. The current app instead **polls Firebase over REST every 3 seconds**. Moving to the SDK listener is a possible next step.
- The documents are a record of how the project was built, including mistakes and fixes. The code in `app/` and `firmware/` is the source of truth.
