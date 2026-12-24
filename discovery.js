'use strict';
(() => {
  const copy = {
  "en": [
    "Scientific Knowledge Discovery with HCLM",
    "My aim is to help scientists decide which observation could overturn a working hypothesis and when the evidence warrants a change in practice. Human-Centered Learning Mechanics (HCLM) gives people a way to specify what progress means, what must be protected and when to stop.",
    "What a prediction leaves open",
    "A black-box predictor can rank likely outcomes. A feature attribution may explain that ranking. Neither the score nor the attribution alone tells us whether another measurement is worth its cost, which earlier decisions a change would overturn or who can approve it.",
    "How I test a proposed change",
    "Before examining outcomes, state the competing explanations, the feasible tests and the risk limit. Compare the next test with stopping. Record the evidence that would reverse the decision, then let a reviewer accept, defer or reject the change. A predictive component can remain opaque while the decision rule is open to inspection.",
    "What this lab establishes",
    "Where I would test it next",
    "HCLM paper",
    "Interpretable models and black boxes",
    "Research programme",
    "This lab studies the planning problem behind that research programme. A policy protects several existing procedures while choosing tests under a hard budget. In the hydraulic data it can satisfy the planning constraints yet lose more correct decisions after the cooler setting changes. This is a reason to require independent checks before adoption.",
    "The strongest opportunities arise where tests compete for scarce time or material. In predictive maintenance, choose a pressure or vibration check to distinguish pump leakage from a change in operating conditions. In environmental monitoring, prioritise a reference sample that could distinguish sensor drift from a real change in water quality. Both uses need prospective trials and measured costs."
  ],
  "fr": [
    "La découverte de connaissances scientifiques avec HCLM",
    "Je cherche à déterminer quelle observation pourrait réfuter une hypothèse et à quel moment les preuves justifient un changement de pratique. Avec Human-Centered Learning Mechanics (HCLM), les personnes responsables définissent les progrès attendus, les acquis à préserver et les conditions d’arrêt.",
    "Les questions que laisse ouvertes une prédiction",
    "Un modèle boîte noire peut classer les résultats possibles. Une analyse de la contribution des variables peut éclairer ce classement. Ces éléments seuls ne disent pas si une mesure supplémentaire vaut son coût, quelles décisions correctes seraient perdues ni qui peut autoriser le changement.",
    "Comment je mets une proposition à l’épreuve",
    "Avant d’examiner les résultats, préciser les hypothèses concurrentes, les essais possibles et la limite de risque. Comparer le prochain essai à l’arrêt. Consigner ce qui ferait changer la décision, puis laisser la personne responsable accepter, différer ou refuser la modification. La règle de décision reste vérifiable même si le prédicteur est opaque.",
    "Ce que montre cette étude",
    "Prochaines pistes à évaluer",
    "Article sur HCLM",
    "Interprétabilité et boîtes noires",
    "Programme de recherche",
    "Cette étude porte sur la planification. La politique doit préserver les bonnes décisions de plusieurs procédures en choisissant des essais sous une limite budgétaire stricte. Sur les données hydrauliques, elle peut satisfaire les contraintes de planification et perdre davantage de bonnes décisions lorsque le régime de refroidissement change. Une vérification indépendante s’impose avant adoption.",
    "Le potentiel est particulièrement important lorsque le temps ou les matériaux sont rares. En maintenance prédictive, on pourrait choisir entre pression et vibration pour distinguer une fuite de pompe d’un changement de régime. En surveillance environnementale, un prélèvement de référence pourrait départager dérive du capteur et variation de la qualité de l’eau. Les deux pistes exigent des essais prospectifs et des coûts mesurés."
  ],
  "nl": [
    "Wetenschappelijke kennis ontdekken met HCLM",
    "Ik wil wetenschappers helpen bepalen welke waarneming een werkhypothese kan weerleggen en wanneer er genoeg bewijs is om de werkwijze aan te passen. Met Human-Centered Learning Mechanics (HCLM) leggen mensen vast wat ze als vooruitgang beschouwen, wat ze willen beschermen en wanneer ze stoppen.",
    "Welke vragen blijven open na een voorspelling?",
    "Een blackboxmodel kan uitkomsten rangschikken naar waarschijnlijkheid. De bijdrage van elk kenmerk kan die rangschikking helpen verklaren. Daarmee weten we nog niet of een extra meting de kosten waard is, welke eerdere beslissingen door de wijziging zouden veranderen of wie de wijziging mag goedkeuren.",
    "Hoe ik een wijzigingsvoorstel toets",
    "Leg vóór de analyse vast welke verklaringen met elkaar concurreren, welke tests uitvoerbaar zijn en welk risico aanvaardbaar is. Vergelijk doorgaan met de volgende test met nu stoppen. Noteer welk bewijs de beslissing zou doen kantelen. Laat een beoordelaar vervolgens de wijziging goedkeuren, uitstellen of afwijzen. Ook als het voorspelmodel moeilijk te doorgronden is, kan de beslisregel controleerbaar zijn.",
    "Wat dit lab laat zien",
    "Waar ik de aanpak verder wil toetsen",
    "Artikel over HCLM",
    "Interpreteerbare modellen en black boxes",
    "Onderzoeksprogramma",
    "In dit lab onderzoeken we hoe we tests kunnen plannen met een vast maximumbudget en tegelijk de juiste beslissingen van verschillende bestaande procedures kunnen behouden. Bij de hydraulische systemen voldoet een strategie tijdens de planning aan de voorwaarden, maar gaan er na een wijziging van de koelerinstelling meer juiste beslissingen verloren. Daarom is een onafhankelijke toets vóór invoering belangrijk.",
    "De aanpak biedt vooral kansen als tests om schaarse tijd of materialen concurreren. Bij voorspellend onderhoud kan een druk- of trillingsmeting helpen om een lekkende pomp te onderscheiden van veranderde bedrijfsomstandigheden. Bij milieumonitoring kan een gericht gekozen referentiemonster uitwijzen of de sensor afwijkt of de waterkwaliteit echt verandert. Voor beide toepassingen zijn prospectieve proeven en gemeten kosten nodig."
  ],
  "vi": [
    "Khám phá tri thức khoa học với HCLM",
    "Tôi nghiên cứu cách chọn quan sát có khả năng bác bỏ một giả thuyết và xác định khi nào bằng chứng đủ mạnh để thay đổi quy trình. Với Human-Centered Learning Mechanics (HCLM), con người đặt mục tiêu cải thiện, xác định những gì cần bảo vệ và quyết định khi nào nên dừng.",
    "Những câu hỏi còn lại sau dự báo",
    "Mô hình hộp đen có thể xếp hạng các kết quả có khả năng xảy ra. Phân tích đóng góp của từng biến có thể giải thích thứ hạng đó. Chỉ dựa vào hai thông tin này, ta chưa biết phép đo tiếp theo có đáng chi phí hay không, những quyết định đúng nào sẽ bị mất và ai có quyền phê duyệt thay đổi.",
    "Cách tôi kiểm tra một đề xuất",
    "Trước khi xem kết quả, hãy nêu các giả thuyết cạnh tranh, phép thử khả thi và giới hạn rủi ro. So sánh việc thử tiếp với dừng lại. Ghi rõ bằng chứng nào sẽ đảo ngược quyết định, rồi để người phụ trách chấp thuận, hoãn hoặc từ chối. Ngay cả khi mô hình dự báo khó diễn giải, ta vẫn có thể kiểm tra quy tắc ra quyết định.",
    "Kết quả của nghiên cứu này",
    "Hướng kiểm chứng tiếp theo",
    "Bài nghiên cứu HCLM",
    "Mô hình diễn giải được và hộp đen",
    "Chương trình nghiên cứu",
    "Nghiên cứu này giải quyết khâu lập kế hoạch. Một chính sách phải bảo vệ nhiều quy trình hiện có khi chọn phép thử trong giới hạn ngân sách cứng. Trên dữ liệu thủy lực, chính sách có thể đáp ứng ràng buộc lúc lập kế hoạch nhưng làm mất nhiều quyết định đúng hơn khi chế độ làm mát thay đổi. Vì vậy, cần kiểm tra độc lập trước khi áp dụng.",
    "Tiềm năng lớn nhất nằm ở những nơi thời gian hoặc vật liệu thử nghiệm khan hiếm. Trong bảo trì dự báo, có thể chọn đo áp suất hay độ rung để phân biệt rò rỉ bơm với thay đổi chế độ vận hành. Trong quan trắc môi trường, có thể ưu tiên mẫu đối chứng giúp phân biệt độ trôi cảm biến với biến đổi chất lượng nước. Cả hai cần thử nghiệm tiến cứu và đo chi phí thực."
  ]
};
  const urls = ["https://arxiv.org/abs/2605.22940", "https://arxiv.org/abs/1811.10154", "https://sites.google.com/view/kim-phuc-tran"];
  const area = document.getElementById('research-direction');
  function add(tag, text, parent) {
    const node = document.createElement(tag);
    node.textContent = text;
    parent.append(node);
    return node;
  }
  function render() {
    const language = document.documentElement.lang.split('-')[0];
    const t = copy[language] || copy.en;
    document.getElementById('discovery-jump').textContent = t[0] + ' ↓';
    area.replaceChildren();
    add('div', 'Kim Phuc Tran  ·  GEMTEX', area).className = 'discovery-by';
    add('h2', t[0], area).id = 'discovery-heading';
    add('p', t[1], area);
    const grid = add('div', '', area);
    grid.className = 'discovery-grid';
    for (const [heading, text] of [[2,3], [4,5], [6,11], [7,12]]) {
      const col = add('div', '', grid);
      add('h3', t[heading], col);
      add('p', t[text], col);
    }
    const links = add('div', '', area);
    links.className = 'discovery-links';
    urls.forEach((url, i) => { add('a', t[8+i]+' ↗', links).href = url; });
  }
  render();
  new MutationObserver(render).observe(document.documentElement, {attributes:true, attributeFilter:['lang']});
})();
