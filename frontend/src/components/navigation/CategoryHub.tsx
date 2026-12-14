import React, { useMemo } from 'react';
import { Link } from 'react-router-dom';
import { usePermissions } from '@/hooks/usePermissions';
import {
  getCategoryById,
  matchPermission,
  type NavCategory,
  type NavItem,
} from '@/navigation/navConfig';

interface CategoryHubProps {
  categoryId: string;
}

function groupItems(items: NavItem[]): { group: string; items: NavItem[] }[] {
  const map = new Map<string, NavItem[]>();
  for (const item of items) {
    const g = item.group || 'Autres';
    if (!map.has(g)) map.set(g, []);
    map.get(g)!.push(item);
  }
  return Array.from(map.entries()).map(([group, groupItems]) => ({ group, items: groupItems }));
}

const CategoryHub: React.FC<CategoryHubProps> = ({ categoryId }) => {
  const { hasPermission, isPlatformSuperAdmin, isPlatformAdmin } = usePermissions();
  const category = getCategoryById(categoryId) as NavCategory | undefined;

  const visibleItems = useMemo(() => {
    if (!category) return [];
    return category.items.filter((item) => matchPermission(hasPermission, item.permission));
  }, [category, hasPermission]);

  if (!category) {
    return <div className="p-6 text-gray-600">Catégorie introuvable.</div>;
  }

  if (category.platformOnly && !(isPlatformSuperAdmin?.() || isPlatformAdmin?.())) {
    return (
      <div className="p-6">
        <h1 className="text-xl font-semibold text-core-navy">Accès restreint</h1>
        <p className="mt-2 text-sm text-gray-600">
          La console SaaS est réservée aux profils éditeur autorisés.
        </p>
      </div>
    );
  }

  const groups = groupItems(visibleItems);

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <div className="w-11 h-11 rounded-md bg-teal-50 flex items-center justify-center">
            <category.icon className="h-6 w-6 text-signal-teal" />
          </div>
          <div>
            <h1 className="text-2xl font-semibold text-core-navy">{category.label}</h1>
          </div>
        </div>
      </div>

      {groups.length === 0 ? (
        <div className="rounded-md border border-dashed border-gray-300 bg-white p-8 text-center text-gray-500">
          Aucune fonctionnalité accessible pour votre profil dans cet espace.
        </div>
      ) : (
        <div className="space-y-8">
          {groups.map(({ group, items }) => (
            <section key={group}>
              <h2 className="text-xs font-semibold uppercase tracking-wider text-gray-500 mb-3">
                {group}
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {items.map((item) => {
                  const soon = item.status === 'coming_soon';
                  const content = (
                    <div
                      className={`h-full rounded-md border bg-white p-5 transition-all ${
                        soon
                          ? 'border-gray-200 opacity-75'
                          : item.highlight
                            ? 'border-signal-teal/40 shadow-sm hover:shadow-md hover:border-signal-teal'
                            : 'border-gray-200 hover:border-signal-teal/50 hover:shadow-sm'
                      }`}
                    >
                      <div className="flex items-start justify-between gap-3 mb-3">
                        <div
                          className={`w-10 h-10 rounded-lg flex items-center justify-center ${
                            item.highlight ? 'bg-signal-teal text-white' : 'bg-teal-50 text-signal-teal'
                          }`}
                        >
                          <item.icon className="h-5 w-5" />
                        </div>
                        {soon && (
                          <span className="text-[10px] font-semibold uppercase tracking-wide px-2 py-1 rounded-full bg-amber-50 text-amber-700 border border-amber-200">
                            À venir
                          </span>
                        )}
                      </div>
                      <h3 className="font-semibold text-core-navy mb-1">{item.label}</h3>
                      <p className="text-sm text-gray-600 leading-snug">{item.description}</p>
                    </div>
                  );

                  if (soon) {
                    return (
                      <div key={item.id} aria-disabled className="cursor-not-allowed">
                        {content}
                      </div>
                    );
                  }

                  return (
                    <Link key={item.id} to={item.href} className="block focus:outline-none focus:ring-2 focus:ring-signal-teal rounded-md">
                      {content}
                    </Link>
                  );
                })}
              </div>
            </section>
          ))}
        </div>
      )}
    </div>
  );
};

export default CategoryHub;
