import { describe, expect, it } from "vitest";

import { presignUpload } from "@/lib/media";

describe("presigned uploads", () => {
  it("are signed for the public storage address when one is set", async () => {
    process.env.S3_PUBLIC_ENDPOINT = "https://s3.example.test";

    const url = new URL(await presignUpload("uploads/a.jpg", "image/jpeg", 10));

    expect(url.origin).toBe("https://s3.example.test");
    expect(url.pathname).toBe(`/${process.env.S3_BUCKET}/uploads/a.jpg`);
  });
});
