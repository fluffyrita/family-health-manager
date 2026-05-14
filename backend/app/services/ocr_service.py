class OCRService:
    def __init__(self):
        self._ocr = None

    @property
    def ocr(self):
        if self._ocr is None:
            try:
                from paddleocr import PaddleOCR
                self._ocr = PaddleOCR(use_angle_cls=True, lang='ch', show_log=False)
            except ImportError:
                raise RuntimeError("PaddleOCR not installed. Run: pip install paddleocr paddlepaddle")
        return self._ocr

    def extract_text(self, image_path: str) -> dict:
        result = self.ocr.ocr(image_path, cls=True)
        if not result or not result[0]:
            return {"text": "", "confidence": 0, "blocks": []}

        blocks = []
        total_confidence = 0
        lines = []

        for line in result[0]:
            box, (text, confidence) = line
            blocks.append({
                "text": text,
                "confidence": confidence,
                "position": box,
            })
            lines.append(text)
            total_confidence += confidence

        avg_confidence = total_confidence / len(blocks) if blocks else 0
        full_text = "\n".join(lines)

        return {
            "text": full_text,
            "confidence": avg_confidence,
            "blocks": blocks,
        }


ocr_service = OCRService()
