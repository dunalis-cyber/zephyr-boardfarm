const PATHS = {
  plus: "M8 3.5v9M3.5 8h9",
  pencil: "M10.5 3.5l2 2-6.75 6.75-2.5.5.5-2.5z",
  cross: "M4.5 4.5l7 7M11.5 4.5l-7 7",
};

export type IconName = keyof typeof PATHS;

/** A decorative icon in the colour of the surrounding text. */
export function Icon({ name }: { name: IconName }) {
  return (
    <svg
      width="16"
      height="16"
      viewBox="0 0 16 16"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      aria-hidden="true"
    >
      <path d={PATHS[name]} strokeLinecap="round" />
    </svg>
  );
}
