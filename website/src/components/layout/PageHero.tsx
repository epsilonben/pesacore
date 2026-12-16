import { Button } from '@/components/ui/Button'

type Action = {
  to: string
  label: string
  variant?: 'primary' | 'secondary'
}

type Props = {
  eyebrow: string
  title: string
  intro: string
  image: string
  imageAlt: string
  actions?: Action[]
}

export function PageHero({ eyebrow, title, intro, image, imageAlt, actions = [] }: Props) {
  return (
    <section className="w-full bg-light-mist section-pad">
      <div className="container-site grid items-center gap-8 lg:grid-cols-2">
        <div>
          <p className="eyebrow">{eyebrow}</p>
          <h1 className="heading-display mt-3">{title}</h1>
          <p className="prose-muted mt-5 max-w-2xl">{intro}</p>
          {actions.length > 0 && (
            <div className="mt-6 flex flex-wrap gap-3">
              {actions.map((action) => (
                <Button key={action.to + action.label} variant={action.variant} to={action.to}>
                  {action.label}
                </Button>
              ))}
            </div>
          )}
        </div>
        <img
          src={image}
          alt={imageAlt}
          className="aspect-[16/10] w-full rounded-md object-cover shadow-soft"
        />
      </div>
    </section>
  )
}
