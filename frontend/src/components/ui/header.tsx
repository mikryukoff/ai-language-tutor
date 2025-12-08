import Link from "next/link";

export function Header() {
    return (
        <header className="w-full bg-[#4c87ff] text-[#1F2937] shadow-sm h-20">
            <div className="mx-auto w-full h-full px-4 md:px-12 lg:px-20 xl:px-[200px] 2xl:px-[240px] flex items-center justify-center">
                <Link
                    href="/"
                    className="text-center text-[36px] font-medium leading-none hover:underline"
                >
                    Главная страница
                </Link>
            </div>
        </header>
    );
}
