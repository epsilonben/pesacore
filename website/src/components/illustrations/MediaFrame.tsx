import { cn } from '@/lib/cn'

type Props = {
  src: string
  alt: string
  className?: string
  imgClassName?: string
  caption?: string
  priority?: boolean
}

export function MediaFrame({ src, alt, className, imgClassName, caption, priority }: Props) {
  return (
    <figure className={cn('media-frame', className)}>
      <img
        src={src}
        alt={alt}
        loading={priority ? 'eager' : 'lazy'}
        decoding="async"
        className={cn('aspect-[4/3] w-full object-cover', imgClassName)}
      />
      {caption && (
        <figcaption className="border-t border-core-navy/5 bg-white/90 px-4 py-2.5 text-xs text-core-navy/55">
          {caption}
        </figcaption>
      )}
    </figure>
  )
}
