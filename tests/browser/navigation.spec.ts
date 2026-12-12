import { expect, test } from './fixtures.js';

const molecule = 'patterns/molecules/test_molecule/test_molecule.html';
const pagePattern = 'patterns/pages/test_page/test_page.html';

test('disclosure preferences survive navigation and the current ancestors open', async ({
    page,
}) => {
    await page.goto(`pattern/${molecule}`);
    const section = page.getByRole('button', {
        name: 'Molecules',
        exact: true,
    });
    const group = page.getByRole('button', {
        name: 'test_molecule',
        exact: true,
    });
    const atoms = page.getByRole('button', { name: 'Atoms', exact: true });
    await expect(section).toHaveAttribute('aria-expanded', 'true');
    await expect(group).toHaveAttribute('aria-expanded', 'true');
    await expect(page.locator('[aria-current="page"]')).toBeVisible();

    await atoms.focus();
    await atoms.press('Space');
    await page.goto(`pattern/${pagePattern}`);
    await expect(atoms).toHaveAttribute('aria-expanded', 'true');
    await expect(section).toHaveAttribute('aria-expanded', 'false');
    await atoms.click();
    await page.goBack();
    await expect(atoms).toHaveAttribute('aria-expanded', 'false');
    await expect(group).toHaveAttribute('aria-expanded', 'true');
});

test('disclosures work when the browser denies access to storage', async ({
    page,
}) => {
    await page.addInitScript(() =>
        Object.defineProperty(globalThis, 'localStorage', {
            get() {
                throw new DOMException('Storage unavailable', 'SecurityError');
            },
        }),
    );
    await page.goto(`pattern/${molecule}`);
    const group = page.getByRole('button', {
        name: 'test_molecule',
        exact: true,
    });
    await expect(group).toHaveAttribute('aria-expanded', 'true');
    await group.click();
    await expect(group).toHaveAttribute('aria-expanded', 'false');
    await group.click();
    await expect(page.locator('[aria-current="page"]')).toBeVisible();
});

for (const legacyScope of ['whole sidebar', 'nested groups']) {
    test(`older templates keep disclosures independent with missing identifiers in the ${legacyScope}`, async ({
        page,
    }) => {
        await page.addInitScript((scope) => {
            document.addEventListener(
                'DOMContentLoaded',
                () => {
                    const nav = document.getElementById('sidebar-nav');
                    if (!nav) {
                        return;
                    }
                    if (scope === 'whole sidebar') {
                        nav.removeAttribute('data-library-root');
                    }
                    const groups =
                        scope === 'whole sidebar'
                            ? '.js-list-item'
                            : '.js-list-item .js-list-item';
                    for (const group of nav.querySelectorAll(groups)) {
                        group.removeAttribute('data-pattern-group');
                        group
                            .querySelector(':scope > button')
                            ?.removeAttribute('aria-expanded');
                    }
                    for (const link of nav.querySelectorAll('[aria-current]')) {
                        link.removeAttribute('aria-current');
                        link.classList.remove('is-active');
                    }
                },
                { capture: true },
            );
        }, legacyScope);

        await page.goto(`pattern/${molecule}?preview=1`);
        const current = page.locator(`a[id="${molecule}"]`);
        await expect(current).toHaveAttribute('aria-current', 'page');
        await expect(current).toHaveClass(/is-active/u);
        await expect(current).toBeVisible();

        const atoms = page.getByRole('button', { name: 'Atoms', exact: true });
        await atoms.click();
        const nested = page.getByRole('button', {
            name: 'test_extends',
            exact: true,
        });
        await nested.click();
        await expect(nested).toHaveAttribute('aria-expanded', 'true');
        await expect(atoms).toHaveAttribute('aria-expanded', 'true');

        await page.reload();
        await expect(current).toBeVisible();
        await expect(atoms).toHaveAttribute(
            'aria-expanded',
            legacyScope === 'whole sidebar' ? 'false' : 'true',
        );
        if (legacyScope === 'whole sidebar') {
            await atoms.click();
        }
        await expect(nested).toHaveAttribute('aria-expanded', 'false');
        await expect(
            page.getByRole('button', { name: 'Pages', exact: true }),
        ).toHaveAttribute('aria-expanded', 'false');
    });
}
test('pattern status is visible and searchable while links keep their names', async ({
    page,
}) => {
    await page.goto('pattern/patterns/molecules/accordion/accordion.html');
    const name = 'accordion.html';
    const status = 'Status: In review';
    await expect(
        page.getByRole('main').getByText(status, { exact: true }),
    ).toBeVisible();
    const entry = page
        .getByRole('navigation')
        .getByRole('link', { name, exact: true });
    await expect(entry).toHaveAccessibleDescription(status);
    await expect(entry.getByText(status)).toBeVisible();

    const search = page.getByRole('textbox', {
        name: 'Search pattern library',
    });
    for (const query of [name, 'in review']) {
        await search.fill(query);
        await search.press('Enter');
        const result = page
            .locator('#js-pattern-search-results-container')
            .getByRole('link', {
                name,
                exact: true,
            })
            .filter({ hasText: status });
        await expect(result).toBeVisible();
        await expect(result).toHaveAccessibleDescription(status);
        await expect(result).toHaveAttribute(
            'href',
            /patterns\/molecules\/accordion\/accordion\.html$/u,
        );
    }
});
