# weights/

Place YOLO model checkpoints here (e.g. `yolov8n.pt`, or a custom-trained
`best.pt`). This folder is intentionally empty in source control; the
`ultralytics` package will download `yolov8n.pt` automatically the first
time the app runs if `YOLO_MODEL_PATH` points here and the file is absent.

To use a custom-trained grocery model instead:

1. Train YOLOv8 on your own product photos (see the "Training a custom
   model" section of the root README.md).
2. Copy the resulting `best.pt` into this folder.
3. Set `YOLO_MODEL_PATH=weights/best.pt` in your `.env` file.
4. Make sure each class name in your trained model matches a
   `detection_label` in the `products` table (Admin Panel -> Products).
