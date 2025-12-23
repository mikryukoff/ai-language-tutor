from voice_recorder import record_audio
from speech_to_text import transcribe_audio, check_audio_quality
from grammar_checker import check_grammar
from spacy_analyzer import SpacyAnalyzer
from semantic_analyzer import HFSemanticAnalyzer


def main():
    print("\n=== ЗАПИСЬ АУДИО ===")
    audio_file = record_audio()
    if not audio_file:
        return

    print("\n=== КАЧЕСТВО АУДИО ===")
    check_audio_quality(audio_file)

    print("\n=== ТРАНСКРИБАЦИЯ ===")
    text = transcribe_audio(audio_file)
    print(text)

    print("\n=== ГРАММАТИКА ===")
    grammar_result = check_grammar(text)

    if grammar_result["status"] != "success":
        print("Проверка грамматики недоступна")
    else:
        errors = grammar_result["errors"]

        if not errors:
            print("Грамматических ошибок не найдено")
        else:
            print(f"Найдено ошибок: {len(errors)}")
            for e in errors:
                suggestion = (
                    ", ".join(e["suggestions"][:3])
                    if e["suggestions"]
                    else "— нет предложений —"
                )

                print(f"- ❌ {e['error']}")
                print(f"  💬 {e['message']}")
                print(f"  💡 Варианты: {suggestion}")

    print("\n=== ЛИНГВИСТИКА ===")
    
    spacy = SpacyAnalyzer()

    analysis = spacy.analyze_text(text)

    if analysis["status"] != "success":
        print("spaCy анализ недоступен")
    else:
        errors = analysis.get("errors", [])
        stats = analysis.get("stats", {})
        suggestions = analysis.get("suggestions", [])

        if errors:
            print(f"Найдено стилистических проблем: {len(errors)}")
            for err in errors:
                print(f"- {err['message']}")
        else:
            print("✓ Стилистических проблем не обнаружено")

        if stats:
            print("\n Статистика текста:")
            print(f"  Слов: {stats.get('total_words')}")
            print(f"  Предложений: {stats.get('total_sentences')}")
            print(f"  Ср. длина предложения: {stats.get('avg_sentence_length'):.1f}")
            print(f"  Читабельность: {stats.get('readability_score')}/10")
            print(f"  Лексическое разнообразие: {stats.get('lexical_diversity')}%")

        if suggestions:
            print("\n💡 Рекомендации:")
            for s in suggestions:
                print(f"- {s}")


    print("\n=== СЕМАНТИКА ===")
    semantic = HFSemanticAnalyzer()
    result = semantic.analyze_semantics(text)

    if result["status"] == "success":
        print(f"\n📊 Оценка связности: {result['overall_coherence_score']}/10")
        for i, issue in enumerate(result["issues"], 1):
            fragment = issue.get("text_fragment", "— не указано —")
            print(f"\n{i}. {issue.get('type', 'UNKNOWN').upper()}")
            # print(f"   Фрагмент: {fragment}")
            print(f"   Проблема: {issue.get('problem', '—')}")
            print(f"   Пример: {issue.get('example_fix', '—')}")

    else:
        print("❌ Семантический анализ не удался")


if __name__ == "__main__":
    main()
