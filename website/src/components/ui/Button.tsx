import { Link } from 'react-router-dom'
import { cn } from '@/lib/cn'

type Variant = 'primary' | 'secondary' | 'ghost'

type Common = {
  variant?: Variant
  className?: string
  children: React.ReactNode
}

type ButtonAsButton = Common &
  React.ButtonHTMLAttributes<HTMLButtonElement> & { to?: undefined; href?: undefined }

type ButtonAsLink = Common & { to: string; href?: undefined } & Omit<
  React.AnchorHTMLAttributes<HTMLAnchorElement>,
  'href'
>

type ButtonAsExternal = Common & { href: string; to?: undefined } & React.AnchorHTMLAttributes<HTMLAnchorElement>

const variants: Record<Variant, string> = {
  primary: 'btn-primary',
  secondary: 'btn-secondary',
  ghost:
    'inline-flex items-center justify-center gap-2 rounded-md px-3 py-2 text-sm font-semibold text-core-navy/80 transition hover:bg-light-mist hover:text-core-navy',
}

export function Button(props: ButtonAsButton | ButtonAsLink | ButtonAsExternal) {
  const variant = props.variant ?? 'primary'
  const classes = cn(variants[variant], props.className)

  if ('to' in props && props.to) {
    const { to, children, className: _c, variant: _v, ...rest } = props
    void _c
    void _v
    return (
      <Link to={to} className={classes} {...rest}>
        {children}
      </Link>
    )
  }

  if ('href' in props && props.href) {
    const { href, children, className: _c, variant: _v, ...rest } = props
    void _c
    void _v
    return (
      <a href={href} className={classes} {...rest}>
        {children}
      </a>
    )
  }

  const { children, className: _c, variant: _v, type = 'button', ...rest } = props as ButtonAsButton
  void _c
  void _v
  return (
    <button type={type} className={classes} {...rest}>
      {children}
    </button>
  )
}
