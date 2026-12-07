BREADBOARD 500 — real-photo sources plus labeled lighting variants

500 images and 500 YOLO detection label files; 420 train, 40 validation, 40 test.
168 source-photo groups; 332 new photometric variants. Source exports may already contain augmentation. This is NOT 500 independent original circuits.

Classes: Breadboard, Capacitor, Component Leg, LED/Diode, IC, Jumper, Resistor, Arduino. LED and diode are deliberately combined because the supplemental source does not distinguish them. Do not claim polarity from this class. No detector training data for buttons, buzzers or transistors is provided. Those parts can be mapped manually in the app. Arduino is present, but examples are limited and drawn from one supplemental project.

SPLITS: All known source-name families and exact-image duplicates stay in one split; evaluation files are not newly augmented. Different photographs of the same physical circuit may still occur under different source names; circuit identities were not supplied. Review before claiming generalization.

PROVENANCE: Existing user-downloaded Roboflow dataset: https://universe.roboflow.com/jbhepner/component-detection-e5wj9/dataset/7 ; user supplied metadata declares Public Domain. Supplemental 80 matched image/label pairs from https://github.com/sparaj333/breadboard-object-detection-cs470 at b3310b3175abf787d10db3f450b63ef4ffe5fc7c. Supplemental source has no stated dataset license. Confirm rights before redistribution or commercial use. Original annotations are reused and remapped; segmentation polygons are converted to their enclosing boxes and out-of-frame bounds are clipped, not manually reannotated; source mistakes can remain. See manifest.json for every output and transformation.

CHECK LABELS before a long run. From the application folder run: python train_dataset.py --data /absolute/path/to/this/folder --epochs 50

Lighting augmentation changes exposure, contrast, subtle white balance, soft shadow and sometimes mild blur. It does not create new components, perspectives, circuit arrangements or true real-world lighting observations. Boxes remain normalized and geometrically unchanged.
