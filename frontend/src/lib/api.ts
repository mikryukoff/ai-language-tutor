"use client";

export const API_BASE_URL =
    process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export type ReadingExercise = {
    content: string;
    questions: Record<string, string>;
};

export type EssayExercise = {
    essay_theme: string;
    essay_rules: string;
};

export type Attempt = {
    attempt_num: number;
    user_id: number;
    reading_exercise_id: number;
    essay_exercise_id: number;
    completed_at: string | null;
};

export type AttemptWithExercises = Attempt & {
    reading_exercise: ReadingExercise;
    essay_exercise: EssayExercise;
};

export type AuthResponse = {
    access_token: string;
    token_type: string;
};

export type ReadingAnswer = { question: string; user_answer: string };
export type ReadingAnswerResult = ReadingAnswer & {
    is_correct: boolean;
    ai_feedback: string;
};

export type ReadingResultResponse = {
    attempt_id: number;
    answers_result: ReadingAnswerResult[];
};

export type EssayErrorItem = {
    error_fragment: string;
    error_type: string;
    explanation: string;
    correction?: string | null;
};

export type EssayResultResponse = EssayExercise & {
    attempt_id: number;
    user_essay: string;
    essay_result: EssayErrorItem[];
    word_count?: number;
    target_words?: number;
};

export type AttemptWithResults = Attempt & {
    reading_results: ReadingResultResponse[];
    essay_results: EssayResultResponse[];
};

export function getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
}

export function saveToken(token: string) {
    if (typeof window === "undefined") return;
    localStorage.setItem("access_token", token);
}

export function clearToken() {
    if (typeof window === "undefined") return;
    localStorage.removeItem("access_token");
}

export function buildAuthHeaders(token: string | null) {
    return token ? { Authorization: `Bearer ${token}` } : undefined;
}

async function apiRequest<T>(
    path: string,
    options: RequestInit = {},
    token?: string | null
): Promise<T> {
    const headers = new Headers(options.headers);
    if (token) {
        headers.set("Authorization", `Bearer ${token}`);
    }
    if (options.body && !headers.has("Content-Type")) {
        headers.set("Content-Type", "application/json");
    }

    const response = await fetch(`${API_BASE_URL}${path}`, {
        ...options,
        headers,
    });

    let data: any = null;
    const isJson =
        response.headers.get("content-type")?.includes("application/json") ?? false;
    if (isJson) {
        data = await response.json().catch(() => null);
    } else {
        data = await response.text().catch(() => null);
    }

    if (!response.ok) {
        const message =
            (data && (data.detail || data.message)) ||
            `Request failed with status ${response.status}`;
        throw new Error(message);
    }

    return data as T;
}

export async function loginUser(
    login: string,
    password: string
): Promise<AuthResponse> {
    return apiRequest<AuthResponse>("/users/authorization", {
        method: "POST",
        body: JSON.stringify({ login, password }),
    });
}

export async function registerUser(
    login: string,
    grade: number,
    password: string
): Promise<AuthResponse> {
    return apiRequest<AuthResponse>("/users/registration", {
        method: "POST",
        body: JSON.stringify({ login, grade, password }),
    });
}

export async function startAttempt(
    token: string
): Promise<AttemptWithExercises> {
    return apiRequest<AttemptWithExercises>(
        "/attempts/start",
        { method: "POST" },
        token
    );
}

export async function endAttempt(
    attemptNum: number,
    token: string
): Promise<Attempt> {
    const params = new URLSearchParams({ attempt_num: attemptNum.toString() });
    return apiRequest<Attempt>(`/attempts/end?${params}`, { method: "GET" }, token);
}

export async function getAttempt(
    attemptNum: number,
    token: string
): Promise<AttemptWithExercises> {
    return apiRequest<AttemptWithExercises>(`/attempts/${attemptNum}`, { method: "GET" }, token);
}

export async function getAttemptResults(
    attemptNum: number,
    token: string
): Promise<AttemptWithResults> {
    return apiRequest<AttemptWithResults>(`/attempts/${attemptNum}/results`, { method: "POST" }, token);
}

export async function listAttempts(
    token: string,
    maxToCheck = 50
): Promise<Attempt[]> {
    const collected: Attempt[] = [];
    for (let attemptNum = 1; attemptNum <= maxToCheck; attemptNum++) {
        try {
            const attempt = await getAttempt(attemptNum, token);
            collected.push(attempt);
        } catch (err) {
            if (
                err instanceof Error &&
                (err.message.includes("404") ||
                    err.message.toLowerCase().includes("not found"))
            ) {
                break;
            }
            // stop on the first non-404 error to avoid hammering the API
            throw err;
        }
    }
    return collected;
}

export async function sendReadingResult(
    attemptNum: number,
    answers: ReadingAnswer[],
    token: string
): Promise<ReadingResultResponse> {
    const params = new URLSearchParams({ attempt_num: attemptNum.toString() });
    return apiRequest<ReadingResultResponse>(
        `/exercises/reading/result?${params.toString()}`,
        {
            method: "POST",
            body: JSON.stringify(answers),
        },
        token
    );
}

export async function sendEssayResult(
    attemptNum: number,
    essay: string,
    token: string
): Promise<EssayResultResponse> {
    const params = new URLSearchParams({
        attempt_num: attemptNum.toString(),
        user_essay: essay,
    });
    return apiRequest<EssayResultResponse>(
        `/exercises/essay/result?${params.toString()}`,
        { method: "POST" },
        token
    );
}
