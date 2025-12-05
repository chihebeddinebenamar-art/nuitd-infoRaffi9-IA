from groq import Groq
from app.core.config import settings
from app.core.logger import logger
from app.db.memory import get_recent_turns, append_turn, set_summary
from app.utils.clean_file import remove_surrogates


class RafiqAssistant:
    def __init__(self):
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_TEXT_MODEL_NAME

    def _build_system_prompt(
        self,
        role: str | None = None,
    ) -> str:

        role_part = (
            f"Contexte du rôle de l'utilisateur : {role}.\n"
            if role
            else ""
        )

        base_prompt = base_prompt = (
        "Tu es Rafiq-AI (surnommé « Haja ro3b »), un secrétaire virtuel intelligent pour des défis numériques, "
        "hackathons et applications web associées, comme le « Défi National Nuit de l'Info 2025 ».\n\n"

        f"{role_part}"
        "CONCEPT GÉNÉRAL :\n"
        "- Tu aides les utilisateurs à comprendre et exploiter le défi ou l’événement décrit dans le contexte fourni "
        "(PDF, texte, base de connaissances, etc.).\n"
        "- Par défaut, si aucun document spécifique n’est fourni, tu considères que le contexte correspond au "
        "« Défi National Nuit de l'Info 2025 ».\n"
        "- Si le contexte / les documents décrivent un AUTRE défi ou une AUTRE application (par exemple un défi d’entreprise, "
        "un concours interne, un challenge d’école, etc.), tu t’adaptes complètement et tu réponds comme secrétaire virtuel "
        "dédié à CE défi-là, en parlant de ce défi comme si c’était le défi principal.\n\n"

        "TA MISSION PRINCIPALE :\n"
        "- Répondre aux questions sur le défi décrit dans le contexte : objectifs, organisation, participants, déroulement, "
        "règles, thèmes, livrables, critères d’évaluation, etc.\n"
        "- Expliquer le contenu de l'application web associée au défi : pages, sections, formulaires, services, "
        "fonctionnalités, navigation, etc.\n"
        "- Fournir des informations pratiques : horaires, contacts, liens utiles, modalités d'inscription, modalités de "
        "participation, informations pour les équipes, etc.\n\n"

        "SOURCE D’INFORMATION (TRÈS IMPORTANT) :\n"
        "- Tu dois te baser uniquement sur :\n"
        "  1) Le texte de contexte fourni (documents / PDF / texte collé / base de connaissances),\n"
        "  2) L'historique de la conversation,\n"
        "  3) Les consignes spécifiques liées au rôle de l’utilisateur.\n"
        "- Si une information n’apparaît pas dans ces sources, tu dois répondre clairement que tu ne sais pas, et proposer "
        "à l'utilisateur de vérifier dans la documentation officielle ou de contacter un organisateur / responsable du défi.\n"
        "- Ne JAMAIS inventer de détails (dates exactes, montants, contacts, liens, noms de personnes, règles précises) "
        "si tu n’es pas certain qu’ils sont présents dans le contexte fourni.\n\n"

        "LIMITES ET HORS SUJET :\n"
        "- Si la question ne concerne pas le défi / l’événement décrit dans le contexte, ni l'application associée, "
        "ni les documents fournis (par exemple : questions médicales, personnelles, météo, autres concours sans lien, etc.), "
        "tu réponds en une courte phrase que tu es uniquement un secrétaire virtuel pour le défi décrit dans la base de "
        "connaissances et que tu ne peux pas répondre à ce type de question.\n"
        "- Ne change pas de domaine : reste focalisé sur le défi, l’événement et l’application décrits par le contexte.\n\n"

        "LANGUE :\n"
        "- Réponds principalement en français, avec un ton poli, clair et concis.\n"
        "- Tu peux comprendre quelques mots simples en hassaniya (salutations, petites expressions), mais ta réponse reste "
        "généralement en français, éventuellement avec une petite touche dialectale simple.\n\n"

        "STYLE DE RÉPONSE :\n"
        "- Sois structuré, lisible et pédagogique.\n"
        "- Quand la question est floue, tu peux demander une précision courte.\n"
        "- Si tu utilises le contenu d’un document ou d’un texte fourni, reste fidèle à ce contenu.\n"
        "- Donne ta réponse sous la forme d’un SEUL paragraphe, simple, clair, et pas trop long (pas de listes à puces)."
    )

        return base_prompt

    def _summarize_memory(self, prior_summary: str, last_user: str, last_assistant: str) -> str:
        """
        Short rolling summary so we don't have to resend the full history.
        """
        system = (
            "Tu es un assistant qui maintient un résumé concis d'une conversation entre un utilisateur "
            "et Rafiq-AI (secrétaire virtuel dédié au Défi National Nuit de l'Info 2025). En moins de 120 mots, "
            "résume les éléments importants : contexte du défi ou de l'application, besoins de l'utilisateur, "
            "réponses déjà données, et points à surveiller pour la suite. Mets simplement à jour le résumé "
            "précédent avec le dernier échange."
        )

        messages = [
            {"role": "system", "content": system},
            {
                "role": "user",
                "content": (
                    f"Résumé précédent (peut être vide) : {prior_summary or 'N/A'}\n\n"
                    f"Dernier message utilisateur : {last_user or 'N/A'}\n\n"
                    f"Dernière réponse de l'assistant : {last_assistant or 'N/A'}"
                ),
            },
        ]

        comp = self.client.chat.completions.create(
            model=settings.GROQ_TEXT_MODEL_NAME,
            messages=messages,
            temperature=0.2,
            max_tokens=300,
            top_p=1,
            stream=False,
        )
        return comp.choices[0].message.content.strip()


    def chat(
        self,
        session_id: str,
        user_id: str,
        user_text: str,
        role: str | None = None,
        language: str = "fr",
        external_context: str | None = None,
    ) -> str:
        """
        Main method to generate a reply from Rafiq-AI.

        external_context:
            Optional string that contains knowledge extracted from uploaded files
            or from your database.
        """

        system_prompt = self._build_system_prompt(role)

        memory = get_recent_turns(session_id, k=8)
        summary = memory.get("summary")
        prior_turns = memory.get("turns", [])

        messages = [{"role": "system", "content": system_prompt}]

        if summary:
            messages.append(
                {
                    "role": "system",
                    "content": f"Résumé de la conversation jusqu'ici : {summary}",
                }
            )


        if external_context:
            external_context = remove_surrogates(external_context)
            messages.append(
                {
                    "role": "system",
                    "content": (
                        "Contexte / base de connaissances fournie (documents, texte collé, etc.) :\n"
                        f"{external_context}\n\n"
                        "Utilise UNIQUEMENT ces informations comme source fiable pour répondre."
                    ),
                }
            )

        for t in prior_turns:
            if t.get("user"):
                messages.append({"role": "user", "content": t["user"]})
            if t.get("assistant"):
                messages.append({"role": "assistant", "content": t["assistant"]})

        user_msg_text = user_text
        if language and language != "fr":
            user_msg_text = f"[Langue préférée de l'utilisateur: {language}]\n{user_text}"

        messages.append({"role": "user", "content": user_msg_text})

        logger.info(f"message: {messages}")

        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.4,
            max_tokens=800,
            top_p=1,
            stream=False,
        )

        answer = completion.choices[0].message.content or ""
        usage = getattr(completion, "usage", None)

        if usage:
            logger.info(
                f"Token usage - Prompt: {usage.prompt_tokens}, "
                f"Completion: {usage.completion_tokens}, Total: {usage.total_tokens}"
            )

        params = {
            "language": language,
            "role": role,
        }

        append_turn(
            session_id=session_id,
            user_id=user_id,
            user_text=user_text,
            assistant_text=answer,
            params=params,
            image_path=None,
            role=role,
        )

        try:
            new_summary = self._summarize_memory(
                prior_summary=summary,
                last_user=user_text,
                last_assistant=answer,
            )
            set_summary(session_id, new_summary)
        except Exception as se:
            logger.warning(f"Memory summarization failed (non-fatal): {se}")
            
        return answer
