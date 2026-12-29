import type { CliArgs } from "../types";

export function getDefaultModel(): string {
  return process.env.AGNES_IMAGE_MODEL || process.env.AGNES_MODEL || "agnes-image-2.1-flash";
}

function getEndpoint(): string {
  if (process.env.AGNES_API_URL) return process.env.AGNES_API_URL;
  const base = (process.env.AGNES_BASE_URL || "https://apihub.agnes-ai.com/v1").replace(/\/+$/g, "");
  return `${base}/images/generations`;
}

function getSize(ar: string | null, size: string | null): string {
  if (size) return size.replace("*", "x");
  if (!ar) return "1024x1024";
  const [w, h] = ar.split(":").map(Number);
  if (!w || !h) return "1024x1024";
  const ratio = w / h;
  if (Math.abs(ratio - 1) < 0.1) return "1024x1024";
  return ratio > 1 ? "1024x768" : "768x1024";
}

export async function generateImage(
  prompt: string,
  model: string,
  args: CliArgs
): Promise<Uint8Array> {
  const apiKey = process.env.AGNES_API_KEY;
  if (!apiKey) throw new Error("AGNES_API_KEY is required");

  if (args.referenceImages.length > 0) {
    console.error("Warning: Reference images not supported with Agnes, ignoring.");
  }

  const size = getSize(args.aspectRatio, args.size);
  const endpoint = getEndpoint();
  console.log(`Generating image with Agnes (${model})...`, { size });

  const res = await fetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${apiKey}`,
    },
    body: JSON.stringify({ model, prompt, size }),
  });

  if (!res.ok) {
    const err = await res.text();
    throw new Error(`Agnes API error (${res.status}): ${err}`);
  }

  const result = (await res.json()) as {
    data?: Array<{ url?: string; b64_json?: string }>;
  };
  const img = result.data?.[0];
  if (img?.b64_json) {
    return Uint8Array.from(Buffer.from(img.b64_json, "base64"));
  }
  if (img?.url) {
    const imgRes = await fetch(img.url);
    if (!imgRes.ok) throw new Error("Failed to download image");
    return new Uint8Array(await imgRes.arrayBuffer());
  }
  throw new Error("No image in response");
}
