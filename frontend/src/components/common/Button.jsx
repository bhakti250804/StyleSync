import { Link } from "react-router-dom";
import "./Button.css";

/**
 * Reusable button component that renders either a React Router <Link> (when `to` is passed)
 * or a native <button>.
 */
export default function Button({
  children,
  variant = "primary",
  size = "md",
  fullWidth = false,
  to,
  type = "button",
  className = "",
  ...rest
}) {
  const classes = [
    "btn",
    `btn-${variant}`,
    `btn-${size}`,
    fullWidth ? "btn-full" : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  if (to) {
    return (
      <Link to={to} className={classes} {...rest}>
        {children}
      </Link>
    );
  }

  return (
    <button type={type} className={classes} {...rest}>
      {children}
    </button>
  );
}
