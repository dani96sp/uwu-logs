document.addEventListener('DOMContentLoaded', function() {
    // Elementos del DOM
    const bossSelect = document.getElementById('boss-select');
    const segmentSelect = document.getElementById('segment-select');
    const typeFilter = document.getElementById('type-filter');
    const sourceFilter = document.getElementById('source-filter');
    const targetFilter = document.getElementById('target-filter');
    const spellFilter = document.getElementById('spell-filter');
    const clearFiltersButton = document.getElementById('clear-filters');
    const eventsContainer = document.querySelector('.combat-log-events');

    // Elementos de paginación
    const firstPageButton = document.getElementById('first-page');
    const prevPageButton = document.getElementById('prev-page');
    const nextPageButton = document.getElementById('next-page');
    const lastPageButton = document.getElementById('last-page');
    const pageInput = document.getElementById('page-input');
    const paginationInfo = document.querySelector('.pagination-info');

    let currentPage = 1;
    let filterTimeout = null;

    // Función para actualizar la URL con los parámetros seleccionados
    function updateURL() {
        const params = new URLSearchParams(window.location.search);
        
        if (bossSelect.value) {
            params.set('boss', bossSelect.value);
            if (segmentSelect.value) {
                params.set('segment', segmentSelect.value);
            } else {
                params.delete('segment');
            }
        } else {
            params.delete('boss');
            params.delete('segment');
        }

        params.set('page', currentPage);

        const newURL = `${window.location.pathname}?${params.toString()}`;
        window.history.pushState({}, '', newURL);
    }

    // Función para actualizar el selector de segmentos
    function updateSegmentSelect() {
        const boss = bossSelect.value;
        segmentSelect.disabled = !boss;
        
        if (!boss) {
            segmentSelect.innerHTML = '<option value="">Seleccionar intento...</option>';
            return;
        }

        const reportId = window.location.pathname.split('/')[2];
        fetch(`/api/combat-logs/segments?report_id=${reportId}&boss=${encodeURIComponent(boss)}`)
            .then(response => response.json())
            .then(data => {
                segmentSelect.innerHTML = '<option value="">Seleccionar intento...</option>';
                data.segments.forEach((segment, index) => {
                    const option = document.createElement('option');
                    option.value = index;
                    option.textContent = `Intento ${index + 1} (${segment.type}) - ${segment.duration}s`;
                    segmentSelect.appendChild(option);
                });
            })
            .catch(error => console.error('Error cargando segmentos:', error));
    }

    // Función para aplicar filtros con debounce
    function applyFilters() {
        if (filterTimeout) {
            clearTimeout(filterTimeout);
        }
        filterTimeout = setTimeout(() => {
            currentPage = 1;
            updateData();
        }, 300);
    }

    // Función para limpiar filtros
    function clearFilters() {
        typeFilter.value = '';
        sourceFilter.value = '';
        targetFilter.value = '';
        spellFilter.value = '';
        currentPage = 1;
        updateData();
    }

    // Función para actualizar los controles de paginación
    function updatePaginationControls(pagination) {
        firstPageButton.disabled = !pagination.has_prev;
        prevPageButton.disabled = !pagination.has_prev;
        nextPageButton.disabled = !pagination.has_next;
        lastPageButton.disabled = !pagination.has_next;
        
        pageInput.value = pagination.current_page;
        pageInput.max = pagination.total_pages;
        
        paginationInfo.textContent = `Mostrando ${pagination.events_per_page} eventos de ${pagination.total_events} (Página ${pagination.current_page} de ${pagination.total_pages})`;
    }

    // Función para obtener la clase del jugador basado en el nombre
    function getPlayerClass(name) {
         // TODO obtener dinámicamente con el fichero CLASSES_DATA.json del log correspondiente que tiene un mapa con el guid del player y su clase
         
        // Aquí deberíamos tener una forma de obtener la clase del jugador
        // Por ahora, hardcodeamos algunos ejemplos
        const playerClasses = {
            'Ascendantdk': 'deathknight',
            // Añadir más jugadores según sea necesario
        };
        return playerClasses[name] || '';
    }

    // Función para actualizar los eventos
    function updateEvents(events) {
        eventsContainer.innerHTML = events.map(event => {
            // Determinar las clases para source y target
            let sourceClass = 'npc-name';
            let targetClass = 'npc-name';
            
            if (event.source_class) {
                sourceClass = `player-name class-${event.source_class}`;
            }
            
            if (event.target_class) {
                targetClass = `player-name class-${event.target_class}`;
            }
            
            // Determinar el nombre del hechizo a mostrar
            let spellName = event.spell_name;
            
            // Determinar la clase del spell
            let spellClass = `spell-name school-${event.school || '0x1'}`;

            // Generar el HTML para la cantidad y extras
            let amountHtml = '';
            if (event.amount !== null && event.amount !== undefined) {
                const isTargetPlayer = event.target_guid && event.target_guid.startsWith('0x07');
                const isCritical = event.critical === '1';
                const isHeal = event.type === 'SPELL_HEAL' || event.type === 'SPELL_PERIODIC_HEAL';
                const amountClasses = ['amount'];
                
                if (isHeal) {
                    amountClasses.push('heal');
                } else if (isTargetPlayer) {
                    amountClasses.push('player');
                } else {
                    amountClasses.push('npc');
                }
                if (isCritical) amountClasses.push('critical');
                
                const amountText = isCritical ? `*${event.amount}*` : event.amount;
                amountHtml = `<span class="${amountClasses.join(' ')}">${amountText}</span>`;

                // Solo incluir extras si tienen un valor distinto de 0
                const extras = [];
                if (event.absorbed && event.absorbed !== '0') extras.push(`A: ${event.absorbed}`);
                if (event.resisted && event.resisted !== '0') extras.push(`R: ${event.resisted}`);
                if (event.blocked && event.blocked !== '0') extras.push(`B: ${event.blocked}`);
                if (event.overkill && event.overkill !== '0') extras.push(`O: ${event.overkill}`);
                
                if (extras.length > 0) {
                    amountHtml += `<span class="extra">(${extras.join(', ')})</span>`;
                }
            }

            return `
                <div class="event-line">
                    <span class="timestamp">[${event.timestamp}]</span>
                    <span class="${sourceClass} source">${event.source}</span>
                    <span>${event.type}</span>
                    <span class="${spellClass}">${spellName}</span>
                    <span class="${targetClass} target">${event.target}</span>
                    ${amountHtml}
                </div>
            `;
        }).join('');
    }

    // Función para actualizar los datos
    function updateData() {
        const params = new URLSearchParams();
        const reportId = window.location.pathname.split('/')[2];
        
        params.set('report_id', reportId);
        params.set('page', currentPage);
        
        // Agregar filtros a los parámetros
        if (typeFilter.value) {
            params.set('filter_type', 'type');
            params.set('filter_value', typeFilter.value);
        }
        if (sourceFilter.value) {
            params.set('filter_type', 'source');
            params.set('filter_value', sourceFilter.value);
        }
        if (targetFilter.value) {
            params.set('filter_type', 'target');
            params.set('filter_value', targetFilter.value);
        }
        if (spellFilter.value) {
            params.set('filter_type', 'spell_name');
            params.set('filter_value', spellFilter.value);
        }

        // Agregar segmento si está seleccionado
        if (bossSelect.value && segmentSelect.value) {
            params.set('boss', bossSelect.value);
            params.set('segment', segmentSelect.value);
        }
        
        fetch(`/api/combat-logs/update?${params.toString()}`)
            .then(response => response.json())
            .then(data => {
                updateEvents(data.events);
                updatePaginationControls(data.pagination);
                updateURL();
            })
            .catch(error => console.error('Error actualizando datos:', error));
    }

    // Event listeners para la paginación
    firstPageButton.addEventListener('click', () => {
        currentPage = 1;
        updateData();
    });

    prevPageButton.addEventListener('click', () => {
        if (currentPage > 1) {
            currentPage--;
            updateData();
        }
    });

    nextPageButton.addEventListener('click', () => {
        currentPage++;
        updateData();
    });

    lastPageButton.addEventListener('click', () => {
        const maxPage = parseInt(pageInput.max);
        if (currentPage !== maxPage) {
            currentPage = maxPage;
            updateData();
        }
    });

    pageInput.addEventListener('change', () => {
        const newPage = parseInt(pageInput.value);
        const maxPage = parseInt(pageInput.max);
        if (newPage >= 1 && newPage <= maxPage) {
            currentPage = newPage;
            updateData();
        } else {
            pageInput.value = currentPage;
        }
    });

    // Event listeners para filtros y selectores
    bossSelect.addEventListener('change', () => {
        updateSegmentSelect();
        currentPage = 1;
        updateData();
    });

    segmentSelect.addEventListener('change', () => {
        currentPage = 1;
        updateData();
    });

    // Event listeners para filtros con soporte para Enter
    function handleFilterKeyPress(e) {
        if (e.key === 'Enter') {
            applyFilters();
        }
    }

    typeFilter.addEventListener('change', applyFilters);
    sourceFilter.addEventListener('keypress', handleFilterKeyPress);
    targetFilter.addEventListener('keypress', handleFilterKeyPress);
    spellFilter.addEventListener('keypress', handleFilterKeyPress);

    clearFiltersButton.addEventListener('click', clearFilters);

    // Inicializar la página
    const urlParams = new URLSearchParams(window.location.search);
    const pageParam = urlParams.get('page');
    if (pageParam) {
        currentPage = parseInt(pageParam);
    }
    updateData();
}); 