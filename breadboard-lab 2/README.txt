BREADBOARD LAB — local learning prototype

WHAT YOU GET
- Photo upload and real live webcam object detection using your existing trained best.pt.
- Stable live labels (3 consecutive matching detections), adjustable confidence, stop/freeze controls.
- A 30-row breadboard diagram with detected component proposals, manually editable terminals, and SVG + connection JSON export.
- Four-point terminal-grid calibration. Click terminal insertion points in a frozen photo to map to named holes.
- Reference comparison and possible supply-to-ground short checking on CONFIRMED connections only.
- Flashing red diagram jumpers with hover/focus error details; reduced-motion preference is respected.
- LED/resistor reference example, a deliberately incorrect demonstration, and custom reference JSON editing.
- Manually add Arduino, button, transistor, buzzer, IC, capacitor and other supported parts.

START ON MAC
1. Extract breadboard-lab.zip. Keep this folder separate from your old project.
2. Open Terminal; type cd followed by a space, drag the extracted breadboard-lab folder into Terminal, press Enter.
3. Run these commands one at a time:
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   python server.py
4. Open http://localhost:8765 in Chrome or Safari. Keep Terminal open.
5. Click Try wiring example, then edit W2 from B10 to B16, confirm and check again to learn the interface.
6. Upload a photo, or click Start live camera and grant camera permission. Freeze & map before checking connections.
7. Stop the server with Control+C. Stop the camera in the app or close its tab when finished.

CAMERA WORKFLOW
The browser reads the webcam; JPEG frames go only to this local server for your YOLO model. There is no hosted upload or external inference service. Stop/freeze releases the camera. Browser permission and macOS camera permission may both be required. Camera permission/physical device streaming was not verified by the agent; test on your device. The included original model is not newly trained and still makes false detections.

DIAGRAM WORKFLOW
The current mapping template is a 30-row terminal grid. Do not use the calibrated automatic hole suggestion for a 63-row board; implement a matching grid first. A–E are connected within each row, F–J separately. Power rail breaks default to after row 15; change the switch to match the real board. Rail geometry varies by manufacturer; manually verify rail hole names instead of assuming the inferred rail position.

For a photo: set corners at A1, J1, J30, A30, in that order. These are grid-hole centers, not plastic corners. Detections produce dashed approximate placements from bounding boxes; these are NOT automatic insertion-point measurements. Edit pins, use Pick in photo or type holes, correct component types, and explicitly confirm every terminal. Confirmed pins replace approximate geometry. The user must identify LED polarity and IC/Arduino pinouts. Bounding boxes cannot establish these reliably.

Live mode shows changing detections. Wiring analysis is performed on frozen, confirmed frames; it does NOT automatically track changing wire connections or validate them continuously. A new camera session or input invalidates previous mapping. Re-freeze and remap after moving the board or changing wiring. Fully automatic live wiring diagnosis needs terminal/keypoint/segmentation annotations and additional tracking; it is not supplied by this object-box dataset.

ERROR CHECKING
Select the LED + resistor reference or enter custom JSON. IDs identify parts: match R1, LED1, W1, W2 in the editor. In the example R1 A10–A15, LED1 anode E15/cathode E16, W1 L+1–B10, W2 L-1–B16. Use an appropriate current-limiting resistor for the LED and supply. The checker compares equivalent internally connected strips in the specified layout. It does not accept every physically different but electrically equivalent layout. Jumpers and resistors can swap ends; polarity-sensitive parts preserve named terminal identity.

Supply and ground must be assigned to actual marked holes. Confirmed jumper paths between those nodes trigger possible-short errors, flashing the involved diagram wires. A component with both leads on one strip is flagged as bypassed. Missing reference parts and endpoint mismatches are reported. Different ICs, button internal contacts, Arduino output states, component values and electrical failures are not simulated. No voltage, resistance, continuity, smoke or safety guarantee is provided. Check a possible short with power off.

DATASET + NEW TRAINING
Extract breadboard-500.zip beside this app folder. The dataset has 500 paired images and labels: 420 train, 40 validation, 40 test. It contains 168 source-photo groups and 332 added exposure/contrast/white-balance/shadow variants. These are not 500 independent circuits. All known source-photo families stay in one split, but different source filenames may show the same physical circuit. Source annotations have not been manually certified; review them before spending hours training.

New dataset classes: Breadboard, Capacitor, Component Leg, LED/Diode (combined), IC, Jumper, Resistor, Arduino. This order is different from the original model even though both contain eight classes. Never mix numeric labels or old data.yaml mappings. No detector examples for buttons, transistors or buzzers have been added; enter those manually. Arduino examples are limited.

With your environment active in the app folder:
   python train_dataset.py --data /full/path/to/breadboard-500 --epochs 50
Optional Apple GPU selection, if supported by your PyTorch installation:
   python train_dataset.py --data /full/path/to/breadboard-500 --epochs 50 --device mps
After training, test on the held-out split using the new model:
   yolo detect val model=/full/path/to/new/best.pt data=/full/path/to/breadboard-500/data-local.yaml split=test
To use the new model without overwriting the bundled original:
   python server.py --model /full/path/to/new/best.pt
Stop an already-running server first. Model names are read from the checkpoint automatically. No new 50-epoch training run was performed by the agent.

SOURCE + RIGHTS
Existing user data: https://universe.roboflow.com/jbhepner/component-detection-e5wj9/dataset/7 (user-supplied metadata: Public Domain).
Supplemental photos and corrected labels: https://github.com/sparaj333/breadboard-object-detection-cs470, commit b3310b3175abf787d10db3f450b63ef4ffe5fc7c. No explicit dataset license was found for that supplemental source. Public access is not a license grant; confirm rights before redistribution or commercial use. Per-file provenance and photometric parameters are in dataset manifest.json.
Ultralytics dependency/model terms apply separately; consult https://www.ultralytics.com/license for your use.

VALIDATION
10 circuit unit tests passed. Browser demo produced wrong-connection and short errors; correcting the jumper cleared them. Python/JS syntax and paired dataset/image integrity checked. See VALIDATION.json for final checks. Webcam hardware and browser photo upload were not fully verified; the upload chooser stalled in the browser test. The detection HTTP service was tested independently with a real project photo.
