import Link from "next/link";

export function Header() {
    return (
        <header className="w-full border-b">
            <div className="mx-auto max-w-5xl flex items-center justify-between py-4 px-4">
                <div className="font-semibold">PolyMatrix</div>
                <nav className="flex gap-4 text-sm">
                    <Link href="#mode1">Режим 1</Link>
                    <Link href="#mode2">Режим 2</Link>
                    <Link href="#mode3">Режим 3</Link>
                </nav>
            </div>
        </header>
    );
}
