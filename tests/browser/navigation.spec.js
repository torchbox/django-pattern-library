import { expect, test } from '@playwright/test';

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
        Object.defineProperty(window, 'localStorage', {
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
