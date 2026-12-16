import sharp from "sharp";

const sizes = [16, 32, 48, 128];
const input = "extension/icons/pricewise.svg";

for (const size of sizes) {
  await sharp(input)
    .resize(size, size)
    .png()
    .toFile(`extension/icons/icon${size}.png`);

  console.log(`Created: icon${size}.png`);
}
