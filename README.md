# Breadboard-Debugger
A local computer vision app that helps students inspect breadboard circuits. It uses YOLO to detect electronic components, creates an editable breadboard diagram, and checks confirmed connections against a reference circuit.

**Status: learning prototype.** Live component detection works independently of wiring analysis. To check wiring, freeze a frame, verify the terminal locations, and select a reference circuit. The app does not automatically diagnose changing wire connections in live video.

## Features

- **Live camera detection** with adjustable confidence and labels that stabilize across consecutive frames.
- **Photo upload** for inspecting existing circuit images.
- **Editable breadboard diagrams** with components, terminals, and jumper wires.
- **Photo-to-hole mapping** using four-point board calibration and user-selected insertion points.
- **Connection checking** against an LED-and-resistor example or a custom reference.
- **Flashing red jumpers** with hover and keyboard-focus explanations for flagged connections.
- **Possible short-circuit warnings** when confirmed jumpers connect the assigned supply and ground nodes.
- **SVG and JSON export** for saving diagrams and connection data.
- **Manual component entry** for Arduino boards, ICs, buttons, transistors, buzzers, and other supported parts.

Camera frames are processed by a Python server on your computer. The app does not send them to a hosted inference service.

## Requirements

- Python 3 with support for the packages in `requirements.txt`
- A modern browser, such as Chrome or Safari
- A trained Ultralytics YOLO detection checkpoint (`best.pt`)
- A webcam for live detection

## Getting started

Download or clone the project, then open Terminal in its folder.

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Place your trained checkpoint here:

```text
models/best.pt
```

Model files are excluded from Git by the suggested `.gitignore`. If you cloned the source repository, you may need to supply the checkpoint yourself. The downloadable app package includes the original trained checkpoint.

Start the app:

```bash
python server.py
```

Open **[http://localhost:8765](http://localhost:8765)** in your browser. Keep Terminal open while using the app. Press **Control + C** in Terminal to stop the server.

To load another trained checkpoint:

```bash
python server.py --model /full/path/to/best.pt
```

Alternatively, `python3 launch.py` creates the local environment, installs dependencies, starts the server, and opens the browser.

## Using the app

### Try the example

Click **Try wiring example**. The example deliberately places jumper `W2` incorrectly, creating a modeled supply-to-ground connection. The flagged wires flash red and show explanations on hover or keyboard focus.

Edit `W2`, change its second terminal from `B10` to `B16`, confirm its terminals, and click **Check circuit** again.

### Inspect your own circuit

1. Upload a clear photo or click **Start live camera** and allow camera access.
2. Use **Freeze & map** when the board is still and your hands are out of view.
3. Click **Set board corners**, then select the terminal-grid hole centers in this order: **A1, J1, J30, A30**. Do not select the outer plastic corners.
4. Review detected parts and correct misclassifications.
5. Edit each component's pins. Enter hole names or use **Pick in photo** to select the actual insertion points.
6. Confirm every terminal, choose a reference circuit, and verify the supply, ground, and rail-split settings.
7. Click **Check circuit**. Hover over flagged diagram wires to read their errors.

Bounding boxes provide approximate diagram placement, not reliable wire endpoints. Moving the board or changing the wiring requires a new frozen frame and updated terminal mapping.

## Breadboard connection model

The current diagram supports a **30-row breadboard**:

- Holes **A–E** are connected within each row.
- Holes **F–J** are connected within each row, separately from A–E.
- Power rails can be continuous or split after row 15.
- Left rail holes use names such as `L+1` and `L-1`; right rails use `R+1` and `R-1`.

Check the real board's internal connections and rail breaks before using this model. Other board sizes require a matching grid implementation.

Reference checks compare the specified layout while accepting holes on equivalent connected strips. They do not recognize every possible electrically equivalent rearrangement.

## Dataset and training

The separate `breadboard-500` dataset contains **500 images with matching YOLO detection labels**:

| Split | Images |
| --- | ---: |
| Training | 420 |
| Validation | 40 |
| Test | 40 |

It contains **168 source-photo groups and 332 added lighting variants**. Variants change exposure, contrast, subtle white balance, soft shadows, and sometimes mild blur. This is not a collection of 500 independent circuits, and source exports may already include augmentation.

Known source-photo families stay in one split. Different filenames may still show the same physical circuit. Review the source annotations before training; their correctness has not been manually certified.

The dataset uses this class mapping:

| ID | Class |
| --- | --- |
| 0 | Breadboard |
| 1 | Capacitor |
| 2 | Component Leg |
| 3 | LED/Diode |
| 4 | IC |
| 5 | Jumper |
| 6 | Resistor |
| 7 | Arduino |

**This mapping differs from the original checkpoint.** LEDs and diodes are combined because the supplemental source does not distinguish them. Do not mix the original and new numeric labels. Buttons, transistors, and buzzers can be entered manually in the app, but detector training examples for those classes are not included.

With the virtual environment active, train from the app folder:

```bash
python train_dataset.py --data /full/path/to/breadboard-500 --epochs 50
```

The script writes `data-local.yaml` with your dataset's absolute location. After training, evaluate the new checkpoint on the held-out test split:

```bash
yolo detect val model=/full/path/to/new/best.pt data=/full/path/to/breadboard-500/data-local.yaml split=test
```

Then restart the app with the new checkpoint using `--model`. The bundled original checkpoint has not been retrained on this dataset; Arduino detection requires a model trained for that class.

## Project structure

```text
breadboard-lab/
├── app/                  # Browser interface, diagram, and camera controls
├── models/               # Local YOLO checkpoints
├── tests/                # Circuit-checking tests
├── tools/                # Dataset preparation and validation
├── circuit.py            # Breadboard connectivity and reference checks
├── server.py             # Local inference and checking API
├── launch.py             # Setup and launch helper
├── train_dataset.py      # Training helper for the new dataset
└── requirements.txt
```

## Tests and limitations

Run the circuit tests with:

```bash
python -m unittest discover -s tests -v
```

The initial checks passed 10 circuit tests, geometry checks, dataset integrity checks, and photo inference. The browser wiring example correctly flagged an incorrect jumper and cleared the warning after correction. Physical webcam streaming and the browser upload workflow were not fully verified during development.

Current limitations:

- Object detection can miss or misclassify components.
- Terminal insertion points, LED polarity, and IC/Arduino pin identities need user confirmation.
- Wiring checks use frozen, confirmed frames, rather than automatic continuous connection tracking.
- The app does not measure voltage, continuity, resistance, or component health.
- Component values, Arduino output states, and IC/button internal behavior are not simulated.
- A possible-short warning is based on the entered connection model, not an electrical measurement. Investigate it with power off.

## Data sources and licensing

- Original user-downloaded dataset: [Component Detection by jbhepner, version 7](https://universe.roboflow.com/jbhepner/component-detection-e5wj9/dataset/7). The supplied metadata declares Public Domain.
- Supplemental photos and corrected labels: [Breadboard Object Detection CS470](https://github.com/sparaj333/breadboard-object-detection-cs470), commit `b3310b3175abf787d10db3f450b63ef4ffe5fc7c`. No explicit dataset license was found for this source; confirm permission before redistribution or commercial use.
- Detection library: [Ultralytics](https://github.com/ultralytics/ultralytics). Its [licensing terms](https://www.ultralytics.com/license) apply separately.

The dataset's `manifest.json` records per-file provenance and transformations. A license for this application's original source code has not yet been selected.
