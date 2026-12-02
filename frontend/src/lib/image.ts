/**
 * Shrink large photos (phone cameras produce 5–10 MB files) before upload.
 * The model only looks at 192×192 pixels, so 1024 px is plenty. Falls back to
 * the original file if the browser can't decode it.
 */
export async function downscale(file: File, maxSide = 1024): Promise<Blob> {
  try {
    // Some older browsers reject the imageOrientation option; retry without it.
    const bitmap = await createImageBitmap(file, { imageOrientation: "from-image" }).catch(() =>
      createImageBitmap(file),
    )
    const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height))
    if (scale === 1 && file.size < 2_000_000) return file
    const canvas = document.createElement("canvas")
    canvas.width = Math.round(bitmap.width * scale)
    canvas.height = Math.round(bitmap.height * scale)
    const ctx = canvas.getContext("2d")!
    // JPEG has no transparency; use white like the training photos' backgrounds.
    ctx.fillStyle = "#fff"
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height)
    bitmap.close()
    const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", 0.9))
    return blob ?? file
  } catch {
    return file
  }
}
