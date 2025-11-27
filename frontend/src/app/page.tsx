import { Header } from "@/components/ui/header";
import { Button } from "@/components/ui/button";

export default function HomePage() {
  return (
    <main className="min-h-screen flex flex-col">
      <Header />
      <section className="flex-1 mx-auto max-w-5xl flex flex-col justify-center gap-4 px-4">
        <h1 className="text-4xl font-bold">
          Тренажёр английского «Мысли-в-текст»
        </h1>
        <p className="text-muted-foreground max-w-xl">
          Здесь будет первый экран из твоей фигмы: описание, CTA-кнопка, блок с режимами и т.д.
        </p>
        <Button size="lg">Начать тренировку</Button>
      </section>
    </main>
  );
}
