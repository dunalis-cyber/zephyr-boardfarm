import type { ComponentProps } from "react";

import styles from "./Button.module.css";
import { Icon, type IconName } from "./Icon.tsx";

interface ButtonProps extends Omit<ComponentProps<"button">, "className"> {
  /** Primary is for the one action that matters, quiet for the others. */
  variant?: "primary" | "quiet";
  icon?: IconName;
}

export function Button({ variant = "quiet", icon, type = "button", children, ...rest }: ButtonProps) {
  return (
    <button type={type} className={`${styles.button} ${styles[variant]}`} {...rest}>
      {icon && <Icon name={icon} />}
      {children}
    </button>
  );
}

interface IconButtonProps extends Omit<ComponentProps<"button">, "className" | "children" | "aria-label"> {
  icon: IconName;
  /** What the button does, for screen readers. */
  label: string;
}

export function IconButton({ icon, label, type = "button", ...rest }: IconButtonProps) {
  return (
    <button type={type} className={styles.icon} aria-label={label} title={label} {...rest}>
      <Icon name={icon} />
    </button>
  );
}
